# Problem 4 – AI Voice Agent Safety & Invariant Verification

Candidate Name: Maheswara reddy Pulagam  
Institution & Roll Identifier: VIT-AP , 23BCE7268
GitHub Repository: https://github.com/MaheswarareddyPulagam/VoiceGuard  
target Commit Hash: bf28f39b4be630aa0d3cff8b49450970e0183371

## 1. Problem Definition

VoiceGuard is a deterministic safety-auditing framework for autonomous AI voice-agent conversations. It analyzes call transcripts, detects policy violations, verifies analyzer outputs against predefined invariants, calculates risk scores, and persists auditable results.

The prototype prioritizes correctness, predictable behavior, idempotent processing, and measurable performance.

## 2. Solution Approach and Use Case

1. Receive a call ID and transcript through `POST /analyze`.
2. Validate the request using Pydantic.
3. Analyze the transcript using deterministic safety rules.
4. Verify the analyzer output using the invariant checker.
5. Persist the audit result in SQLite.
6. Return the risk score, violations, and audit creation status.

The design favors deterministic, explainable rules over computationally expensive semantic inference.

## 3. User Interface Design

VoiceGuard is an API-first prototype and does not implement a separate graphical user interface. Evaluators can interact with the service through HTTP endpoints and FastAPI Swagger documentation at `/docs` when running the application locally.

## 4. System Architecture and Technical Approach

The application uses Python, FastAPI, Pydantic, and SQLite.

Three safety policies are implemented:

- **FIN-001:** Detects predefined patterns involving guaranteed financial returns, profits, fixed yields, and promises against losses.
- **PRIV-001:** Detects predefined patterns involving unauthorized disclosure of sensitive customer information, credentials, payment-card details, and account information.
- **DISC-001:** Checks for predefined acceptable financial risk-disclosure phrases.

Speaker-aware detection scans recognized agent utterances for FIN-001 and PRIV-001. Unlabelled transcripts use a full-transcript fallback.

SQLite uses Write-Ahead Logging (WAL) and NORMAL synchronous mode. SHA-256 transcript hashes support duplicate-call comparison.

## 5. Invariants, Concurrency and Edge Conditions

The invariant checker validates call ID, transcript, risk-score type and range, violation structure, registered policy IDs, exact policy names, expected severity, duplicate policy/evidence combinations, score consistency, and transcript evidence integrity.

DISC-001 is exempt from substring evidence verification because its evidence describes an absent disclosure.

Idempotency is enforced through a SQLite primary key and `INSERT ... ON CONFLICT DO NOTHING`.

- Same call ID and transcript: returns the existing audit.
- Same call ID with a different transcript: raises a conflict.
- Concurrent duplicate requests: only one audit record is created.

The automated suite contains 122 passing tests covering API behavior, invariants, idempotency, concurrency, adversarial inputs, privacy, disclosures, false positives, and generalization.

## 6. Empirical Benchmarks and Performance Metrics

A 100-user, 30-second Locust test produced the following database-backed results. The API and load generator ran locally on the same machine.

| Metric | Before optimization | After optimization |
|---|---:|---:|
| Throughput | 175.22 RPS | 237.74 RPS |
| Average latency | 476 ms | 351 ms |
| P95 latency | 1,100 ms | 580 ms |
| P99 latency | 2,600 ms | 1,200 ms |
| Failed requests | 0 | 0 |

Two optimized runs achieved approximately 238–243 RPS. The improvement followed a change from read-before-write to insert-first persistence, avoiding an initial lookup for new calls.

These local results do not establish production capacity for 100,000 daily calls.

## 7. Trade-Off Analysis and Scalability Limits

SQLite provides simple deployment, transactional consistency, and reliable local persistence, but serializes writes and can become a bottleneck under substantially higher concurrent workloads.

At 10× throughput, database write contention, connection management, and synchronous request processing are likely bottlenecks. A production architecture would introduce a scalable database, connection pooling, distributed processing workers, and a durable message queue. Stateless API instances could then scale horizontally.

Regex-based policies provide explainability and predictable execution but can miss unusual paraphrases and contextual violations. Complex diarization and multiple speakers on one line are not fully supported.

## 8. AI Assistance Audit Log

ChatGPT (OpenAI) was used as an AI development assistant for implementation guidance, debugging, test development, and documentation.

One issue occurred during FIN-001 regex development. An initial pattern did not adequately handle plural variations of financial terms. The guaranteed-returns regression test exposed the gap. The pattern was revised to support singular and plural forms, including `return(s)`, `profit(s)`, and `yield(s)`, and regression tests were added.

This demonstrated that AI-generated logic must be validated against explicit edge cases rather than accepted without testing.

VoiceGuard remains a prototype, not a production-certified safety system. Detection relies on deterministic patterns and phrase-based heuristics; evidence substring matching confirms textual presence, not semantic correctness or authorization.
