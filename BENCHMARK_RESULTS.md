# VoiceGuard – Benchmark Results

## 1. Overview

This document records the performance tests carried out on VoiceGuard during development.

The main objective was to understand how quickly the application could analyze transcripts and persist audit results under concurrent requests. I also wanted to identify whether the rule engine or SQLite persistence was becoming the main performance bottleneck.

All reported load tests were conducted locally on the same machine running both the API and Locust. These results should therefore be treated as prototype measurements rather than production infrastructure benchmarks.

## 2. Database-Backed API Benchmark

The initial and optimized API versions were tested using Locust with the following configuration:

| Setting | Value |
|---|---:|
| Concurrent users | 100 |
| Test duration | 30 seconds |
| Spawn rate | 10 users/second |
| Wait time between requests | 0 seconds |
| Transcript samples | 5 |
| Persistence | SQLite enabled |

### Results

| Metric | Before optimization | After optimization |
|---|---:|---:|
| Total requests | 5,156 | 6,824 |
| Throughput | 175.22 RPS | 237.74 RPS |
| Average latency | 476 ms | 351 ms |
| Median latency | 430 ms | 330 ms |
| P95 latency | 1,100 ms | 580 ms |
| P99 latency | 2,600 ms | 1,200 ms |
| Maximum latency | 6,200 ms | 3,700 ms |
| Failed requests | 0 | 0 |

A second optimized run achieved 7,091 requests at approximately 243.13 RPS, with an average latency of 343 ms.

The two optimized runs were reasonably consistent, reaching approximately 238–243 requests per second.

## 3. What Changed

The main persistence optimization was changing the database write flow from read-before-write to insert-first.

Previously, the application performed an initial lookup before inserting a new audit record. The optimized approach attempts the insert directly using:

`INSERT ... ON CONFLICT(call_id) DO NOTHING`

If the call ID already exists, the application retrieves the existing record and compares the transcript hash. This preserves idempotency while avoiding an unnecessary lookup for new calls.

Compared with the initial benchmark, the second optimized run showed:

- Approximately 35.7% higher throughput.
- Approximately 26.3% lower average latency.
- Approximately 47.3% lower P95 latency.
- Approximately 53.8% lower P99 latency.

No failed requests were recorded in these benchmark runs.

## 4. Analyzer-Only Benchmark

I also measured the analysis logic separately using the benchmark endpoint, which does not persist results to SQLite.

| Metric | Result |
|---|---:|
| Total requests | 19,235 |
| Throughput | 652.20 RPS |
| Average latency | 111 ms |
| Median latency | 90 ms |
| P95 latency | 240 ms |
| P99 latency | 330 ms |
| Maximum latency | 390 ms |
| Failed requests | 0 |

CPU utilization exceeded 90% during this test.

This benchmark helps isolate the analysis path, but it is not directly comparable to the database-backed API test because it skips persistence and uses a different request-processing path.

## 5. Rule Engine Microbenchmark

The rule engine was also tested independently with increasing numbers of transcript analyses.

| Number of analyses | Total time | Average time | P95 | P99 |
|---|---:|---:|---:|---:|
| 1,000 | 0.102 s | 0.1019 ms | 0.1628 ms | 0.1907 ms |
| 10,000 | 1.452 s | 0.1445 ms | 0.2390 ms | 0.4323 ms |
| 100,000 | 12.717 s | 0.1267 ms | 0.2484 ms | 0.3218 ms |

The analyzer maintained relatively consistent execution times across these test sizes. These are isolated rule-engine measurements, not end-to-end API throughput figures.

## 6. SQLite Sequential Write Benchmark

A separate test measured SQLite transaction performance using 10,000 sequential insert transactions.

| Metric | Result |
|---|---:|
| Transactions | 10,000 |
| Total time | 51.836 seconds |
| Average transaction time | 5.178 ms |
| P95 transaction time | 7.386 ms |
| P99 transaction time | 15.607 ms |
| Throughput | 192.91 transactions/second |

This was a sequential test, not a concurrent database contention test. It gives a useful baseline for write performance but does not establish the maximum capacity of SQLite under concurrent production traffic.

## 7. Observations and Limitations

The tests indicate that the rule engine itself is relatively lightweight. Database persistence and request concurrency have a greater effect on end-to-end latency.

The insert-first approach improved the measured API throughput and reduced tail latency. However, SQLite still serializes writes, so increasing concurrency may eventually lead to contention.

All measurements were collected on one local machine. Results can vary with hardware, CPU load, storage performance, operating system, and workload characteristics.

The challenge requirement of 100,000 calls per day has not been demonstrated through these tests. A production deployment would require testing on representative infrastructure, with realistic transcript sizes, sustained traffic, database contention, and failure scenarios.

## 8. Conclusion

The benchmarks helped identify and improve an unnecessary database lookup in the audit persistence flow. The optimized API consistently achieved approximately 238–243 requests per second in the reported local tests, with no failed requests.

These results provide a useful performance baseline for VoiceGuard. They also highlight where further work would be needed before considering a larger deployment, particularly around database scalability and sustained concurrent workloads.
