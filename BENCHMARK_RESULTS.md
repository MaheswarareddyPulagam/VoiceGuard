# VoiceGuard – Performance Benchmark Results

**Benchmark date:** 6 December 2026

## 1. Test Environment and Configuration

- API: FastAPI with Uvicorn
- Database: SQLite 3.42.0
- Journal mode: WAL
- Synchronous mode: NORMAL
- Load testing tool: Locust 2.32.10
- Concurrent users: 100
- Test duration: 30 seconds
- User spawn rate: 10 users/second
- Wait time: 0 seconds
- API and Locust ran on the same Windows machine.
- Five representative transcripts were used.
- Each request generated a unique call ID.

The database-backed tests exercised POST `/analyze`. The no-database tests exercised POST `/benchmark/analyze`, which skips persistence.

## 2. Database-backed Performance: Before and After Optimization

| Metric | Before optimization | Optimized run 1 | Optimized run 2 |
|---|---:|---:|---:|
| Total requests | 5,156 | 7,091 | 6,824 |
| Throughput (RPS) | 175.22 | 243.13 | 237.74 |
| Average latency (ms) | 476 | 343 | 351 |
| Median latency (ms) | 430 | 330 | 330 |
| P95 latency (ms) | 1,100 | 610 | 580 |
| P99 latency (ms) | 2,600 | 1,200 | 1,200 |
| Maximum latency (ms) | 6,200 | 3,100 | 3,700 |
| Failed requests | 0 | 0 | 0 |

### Observed improvement

Comparing optimized run 2 with the original baseline:

- Throughput increased by approximately 35.7%.
- Average response latency decreased by approximately 26.3%.
- P95 latency decreased by approximately 47.3%.
- P99 latency decreased by approximately 53.8%.
- Both optimized runs completed with zero failed requests.

The two optimized runs produced similar throughput, at approximately 238–243 requests per second.

## 3. Optimization Implemented

The audit persistence path was changed from a read-before-write transaction to an insert-first approach.

The updated implementation:

1. Validates the analyzer result and calculates a SHA-256 transcript hash.
2. Attempts an atomic INSERT using `ON CONFLICT(call_id) DO NOTHING`.
3. Uses the call_id primary key to protect against concurrent duplicate inserts.
4. Returns immediately when a new record is inserted.
5. Retrieves and verifies the existing record only when a duplicate call ID is encountered.
6. Raises `DuplicateCallConflict` if the same call ID is reused with different transcript content.

The connection uses SQLite autocommit mode (`isolation_level=None`), allowing the INSERT statement to commit atomically without an explicit `BEGIN IMMEDIATE` and `COMMIT` sequence.

This removes unnecessary database operations from the normal new-call path.

## 4. No-Database Reference Benchmark

The analyzer-only endpoint was tested separately under a 100-user, 30-second, zero-wait workload.

| Metric | Result |
|---|---:|
| Total requests | 19,235 |
| Throughput | 652.20 RPS |
| Average latency | 111 ms |
| Median latency | 90 ms |
| P95 latency | 240 ms |
| P99 latency | 330 ms |
| Failed requests | 0 |

This endpoint skips database persistence. Its Locust script also performs less response validation than the database-backed script. Locust reported CPU usage above 90% during this test.

Therefore, this is an analyzer-only reference benchmark, not a directly equivalent comparison with the database-backed results.

## 5. Additional Component Benchmarks

### Rule-engine microbenchmark

The rule engine was measured independently of HTTP and database persistence.

| Analyzer calls | Average latency | P95 latency | P99 latency | Throughput |
|---|---:|---:|---:|---:|
| 1,000 | 0.1019 ms | 0.1628 ms | 0.1907 ms | 9,774.87/sec |
| 10,000 | 0.1445 ms | 0.2390 ms | 0.4323 ms | 6,886.74/sec |
| 100,000 | 0.1267 ms | 0.2484 ms | 0.3218 ms | 7,863.42/sec |

These measurements cover analyzer execution only, excluding HTTP, database, network, and concurrent-load overhead.

### Sequential SQLite benchmark

A separate benchmark executed 10,000 sequential SQLite write transactions using a temporary database:

- Total duration: 51.836 seconds
- Average transaction latency: 5.178 ms
- P95 latency: 7.386 ms
- P99 latency: 15.607 ms
- Throughput: 192.91 transactions/second

This is a sequential benchmark, not a concurrent contention test.

## 6. Correctness Validation

The latest complete automated test run reported:

- Total tests passed: **122**
- Failed tests: **0**
- Warnings: **1**

The warning was a Starlette/AnyIO deprecation warning involving `BlockingPortal`; it did not cause a test failure.

The test suite covers API behavior, safety policies, invariant verification, idempotency, concurrency, adversarial inputs, privacy, disclosures, false positives, and generalization.

The idempotency tests cover:

- Creating a new audit record.
- Repeated requests with the same call ID and transcript.
- Conflicting transcripts using an existing call ID.
- Concurrent duplicate requests creating only one audit record.

## 7. Limitations

- Benchmarks were performed on a single Windows machine with both the API and Locust load generator running locally.
- Locust reported CPU usage above 90% during the no-database stress test.
- The no-database and database-backed tests use different endpoints and response-validation behavior.
- Results are local experimental measurements, not production capacity guarantees.
- SQLite WAL supports concurrent readers but still serializes writes.
- Only two optimized database-backed benchmark runs were recorded; more repetitions would improve confidence.
- The 100-user test does not establish the ability to sustain 100,000 calls per day in a production deployment.

## 8. Conclusion

The insert-first persistence optimization improved measured throughput and reduced response latency across two optimized database-backed benchmark runs.

The latest automated test run passed all 122 tests. Both optimized database-backed stress tests completed with zero failed requests.

The implementation retains SQLite primary-key protection and transcript-hash verification for idempotency and concurrent duplicate handling. Further distributed load testing and production infrastructure evaluation are required before making production-scale capacity claims.