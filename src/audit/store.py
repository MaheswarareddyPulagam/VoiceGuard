
import json
import sqlite3
import hashlib
import logging
import time

from pathlib import Path
from contextlib import closing

from src.safety.invariant_checker import verify_result


logger = logging.getLogger("voiceguard.database")

DB_PATH = Path("voiceguard.db")


class DuplicateCallConflict(Exception):
    """Raised when a call ID is reused with different transcript content."""


def _connect(call_id=None):
    """
    Open a SQLite connection.

    isolation_level=None enables SQLite autocommit mode.
    Each INSERT statement is therefore committed atomically
    without requiring an explicit BEGIN / COMMIT.
    """
    total_start = time.perf_counter()

    connect_start = time.perf_counter()

    connection = sqlite3.connect(
        DB_PATH,
        timeout=10,
        isolation_level=None
    )

    sqlite_connect_ms = (
        time.perf_counter() - connect_start
    ) * 1000

    connection.row_factory = sqlite3.Row

    synchronous_start = time.perf_counter()

    connection.execute("PRAGMA synchronous=NORMAL")

    synchronous_pragma_ms = (
        time.perf_counter() - synchronous_start
    ) * 1000

    total_setup_ms = (
        time.perf_counter() - total_start
    ) * 1000

    logger.debug(
        "DB_CONNECTION_SETUP call_id=%s "
        "sqlite_connect_ms=%.3f "
        "synchronous_pragma_ms=%.3f "
        "total_setup_ms=%.3f",
        call_id,
        sqlite_connect_ms,
        synchronous_pragma_ms,
        total_setup_ms
    )

    return connection


def _hash_transcript(transcript: str) -> str:
    """Calculate a SHA-256 hash of the transcript."""
    return hashlib.sha256(
        transcript.encode("utf-8")
    ).hexdigest()


def _matches_transcript(existing, transcript_hash: str) -> bool:
    """
    Compare an existing audit record with an incoming transcript.

    The fallback supports older records where transcript_hash
    may not yet have been populated.
    """
    stored_hash = existing["transcript_hash"]

    if stored_hash is None:
        stored_hash = _hash_transcript(existing["transcript"])

    return stored_hash == transcript_hash


def initialize_db() -> None:
    """
    Initialize the audit database and enable WAL mode.

    Also migrates older databases by adding and backfilling
    transcript_hash when necessary.
    """
    with closing(_connect()) as conn:

        conn.execute("PRAGMA journal_mode=WAL")

        conn.execute("PRAGMA synchronous=NORMAL")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS call_audits (
                call_id TEXT PRIMARY KEY,
                transcript TEXT NOT NULL,
                status TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                violations_json TEXT NOT NULL,
                transcript_hash TEXT
            )
            """
        )

        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(call_audits)"
            ).fetchall()
        }

        if "transcript_hash" not in columns:
            conn.execute(
                """
                ALTER TABLE call_audits
                ADD COLUMN transcript_hash TEXT
                """
            )

        # Backfill records created by the earlier schema.
        rows = conn.execute(
            """
            SELECT call_id, transcript
            FROM call_audits
            WHERE transcript_hash IS NULL
            """
        ).fetchall()

        if rows:
            conn.execute("BEGIN")

            try:
                conn.executemany(
                    """
                    UPDATE call_audits
                    SET transcript_hash = ?
                    WHERE call_id = ?
                    """,
                    [
                        (
                            _hash_transcript(row["transcript"]),
                            row["call_id"]
                        )
                        for row in rows
                    ]
                )

                conn.execute("COMMIT")

            except Exception:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                raise


def _to_dict(row):
    """Convert a SQLite audit row into the API response structure."""
    return {
        "call_id": row["call_id"],
        "status": row["status"],
        "risk_score": row["risk_score"],
        "violations": json.loads(row["violations_json"])
    }


def save_or_get_audit(
    call_id: str,
    transcript: str,
    result: dict
):
    """
    Insert a new audit record or return an existing identical record.

    New-call path:
        1. Validate the analyzer result.
        2. Calculate transcript hash.
        3. Execute one atomic INSERT.
        4. Return created=True.

    Duplicate-call path:
        1. INSERT is ignored by the call_id primary key.
        2. Retrieve the existing record.
        3. Compare transcript hashes.
        4. Return created=False or raise DuplicateCallConflict.

    Concurrency safety is enforced by the SQLite PRIMARY KEY.
    """

    total_start = time.perf_counter()

    validation_ms = 0.0
    connection_ms = 0.0
    lookup_ms = 0.0
    write_ms = 0.0
    close_ms = 0.0

    conn = None

    try:
        # 1. Validate the analyzer output and calculate the hash.
        stage_start = time.perf_counter()

        verify_result(call_id, transcript, result)

        transcript_hash = _hash_transcript(transcript)

        validation_ms = (
            time.perf_counter() - stage_start
        ) * 1000

        # 2. Open a connection.
        stage_start = time.perf_counter()

        conn = _connect(call_id=call_id)

        connection_ms = (
            time.perf_counter() - stage_start
        ) * 1000

        # 3. Attempt an atomic insert.
        #
        # isolation_level=None means this statement runs in
        # SQLite autocommit mode.
        #
        # The statement itself is atomic. We do not need
        # BEGIN IMMEDIATE or an explicit COMMIT.
        #
        # The primary key on call_id handles concurrent duplicates.

        stage_start = time.perf_counter()

        cursor = conn.execute(
            """
            INSERT INTO call_audits (
                call_id,
                transcript,
                status,
                risk_score,
                violations_json,
                transcript_hash
            )
            VALUES (?, ?, 'completed', ?, ?, ?)
            ON CONFLICT(call_id) DO NOTHING
            """,
            (
                call_id,
                transcript,
                result["risk_score"],
                json.dumps(result["violations"]),
                transcript_hash
            )
        )

        # Includes SQLite writer-lock waiting and the
        # statement's automatic commit.
        write_ms = (
            time.perf_counter() - stage_start
        ) * 1000

        # 4. A new record was successfully inserted.
        if cursor.rowcount == 1:
            return {
                "call_id": call_id,
                "status": "completed",
                "risk_score": result["risk_score"],
                "violations": result["violations"]
            }, True

        # 5. The call_id already exists.
        # Fetch the existing record only on the duplicate path.
        stage_start = time.perf_counter()

        existing = conn.execute(
            """
            SELECT *
            FROM call_audits
            WHERE call_id = ?
            """,
            (call_id,)
        ).fetchone()

        lookup_ms = (
            time.perf_counter() - stage_start
        ) * 1000

        # Defensive check: a skipped insert should have
        # an existing record for this primary key.
        if existing is None:
            raise RuntimeError(
                "Insert was skipped due to a call_id conflict, "
                "but the existing audit record could not be found."
            )

        # 6. Reject reuse of a call_id with different content.
        if not _matches_transcript(existing, transcript_hash):
            raise DuplicateCallConflict(
                f"Call ID {call_id} already exists "
                "with different transcript content."
            )

        # 7. Identical retry: return the existing audit.
        return _to_dict(existing), False

    finally:
        # 8. Close the connection on every execution path.
        if conn is not None:
            close_start = time.perf_counter()

            conn.close()

            close_ms = (
                time.perf_counter() - close_start
            ) * 1000

        # 9. Record performance diagnostics.
        total_ms = (
            time.perf_counter() - total_start
        ) * 1000

        measured_ms = (
            validation_ms
            + connection_ms
            + lookup_ms
            + write_ms
            + close_ms
        )

        unaccounted_ms = max(
            0.0,
            total_ms - measured_ms
        )

        # DEBUG avoids writing a performance log for every
        # request at the normal INFO logging level.
        logger.debug(
            "DB_PERFORMANCE call_id=%s "
            "validation_ms=%.3f "
            "connection_ms=%.3f "
            "write_ms=%.3f "
            "lookup_ms=%.3f "
            "close_ms=%.3f "
            "unaccounted_ms=%.3f "
            "total_ms=%.3f",
            call_id,
            validation_ms,
            connection_ms,
            write_ms,
            lookup_ms,
            close_ms,
            unaccounted_ms,
            total_ms
        )
