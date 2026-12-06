
import sqlite3
import tempfile
import time
import statistics
import uuid
from pathlib import Path

def run_database_benchmark(total_calls=1000):
    db_path = Path(tempfile.gettempdir()) / "voiceguard_db_benchmark.db"

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path, timeout=10)

    conn.execute("""
        CREATE TABLE call_audits (
            call_id TEXT PRIMARY KEY,
            transcript TEXT NOT NULL,
            status TEXT NOT NULL,
            risk_score INTEGER NOT NULL,
            violations_json TEXT NOT NULL,
            transcript_hash TEXT
        )
    """)

    latencies = []
    start = time.perf_counter()

    for i in range(total_calls):
        call_start = time.perf_counter()

        conn.execute("BEGIN IMMEDIATE")
        conn.execute("""
            INSERT INTO call_audits
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()),
            "Synthetic transcript",
            "completed",
            0,
            "[]",
            str(uuid.uuid4())
        ))
        conn.commit()

        latencies.append(
            (time.perf_counter() - call_start) * 1000
        )

    total_time = time.perf_counter() - start

    ordered = sorted(latencies)

    print("Database benchmark")
    print("Calls:", total_calls)
    print("Total time:", round(total_time, 3), "seconds")
    print("Average:", round(statistics.mean(latencies), 3), "ms")
    print("P95:", round(ordered[int(0.95 * len(ordered))], 3), "ms")
    print("P99:", round(ordered[int(0.99 * len(ordered))], 3), "ms")
    print("Throughput:", round(total_calls / total_time, 2), "calls/sec")

    conn.close()
    db_path.unlink(missing_ok=True)


if __name__ == "__main__":
    run_database_benchmark(10000)
