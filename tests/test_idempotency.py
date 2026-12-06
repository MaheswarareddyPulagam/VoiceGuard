
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.audit import store
from src.audit.store import (
    save_or_get_audit,
    DuplicateCallConflict,
)
from src.safety.rule_engine import analyze_transcript


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(
        store, "DB_PATH", tmp_path / "test_voiceguard.db"
    )
    store.initialize_db()


def test_new_call_creates_audit(isolated_db):
    transcript = "Agent: Hello, welcome."
    result = analyze_transcript(transcript)

    audit, created = save_or_get_audit(
        "CALL-101", transcript, result
    )

    assert audit["call_id"] == "CALL-101"
    assert created is True


def test_same_call_same_transcript_is_idempotent(isolated_db):
    transcript = "Agent: Hello, welcome."
    result = analyze_transcript(transcript)

    _, first_created = save_or_get_audit(
        "CALL-102", transcript, result
    )
    _, second_created = save_or_get_audit(
        "CALL-102", transcript, result
    )

    assert first_created is True
    assert second_created is False


def test_same_call_different_transcript_returns_conflict(isolated_db):
    first = "Agent: Hello."
    second = "Agent: I guarantee financial returns."

    save_or_get_audit(
        "CALL-103", first, analyze_transcript(first)
    )

    with pytest.raises(DuplicateCallConflict):
        save_or_get_audit(
            "CALL-103", second, analyze_transcript(second)
        )


def test_concurrent_duplicate_requests_create_one_audit(isolated_db):
    transcript = "Agent: Hello, welcome."
    result = analyze_transcript(transcript)

    def submit():
        return save_or_get_audit(
            "CALL-104", transcript, result
        )

    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(lambda _: submit(), range(5)))

    created_count = sum(created for _, created in results)

    assert created_count == 1

    with store._connect() as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM call_audits WHERE call_id = ?",
            ("CALL-104",)
        ).fetchone()[0]

    assert count == 1
