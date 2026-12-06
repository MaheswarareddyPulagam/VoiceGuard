# Problem 4 – AI Voice Agent Safety & Invariant Verification

Candidate Name: Maheswara reddy Pulagam  
Institution & Roll Identifier: VIT-AP , 23BCE7268
GitHub Repository: https://github.com/MaheswarareddyPulagam/VoiceGuard  
target Commit Hash: bf28f39b4be630aa0d3cff8b49450970e0183371

## 1. Problem Definition

VoiceGuard is a safety-auditing framework for autonomous AI voice-agent conversations. It analyzes call transcripts, detects predefined policy violations, verifies analyzer outputs against system invariants, calculates risk scores, and stores auditable results.

The main objective is to make safety checks predictable, explainable, and suitable for automated testing.

## 2. Solution Approach and Use Case

A call transcript enters the system through `POST /analyze`. The application validates the request, applies safety rules, checks the analyzer output, and stores the result in SQLite. It then returns the risk score, detected violations, and audit creation status.

The design favors deterministic and explainable checks rather than relying entirely on probabilistic decisions.

## 3. User Interface Design

VoiceGuard is an API-based prototype and does not have a separate graphical interface. Users and evaluators can interact with it through HTTP endpoints and FastAPI Swagger documentation at `/docs` when running the application locally.

## 4. System Architecture and Technical Approach

The application uses Python, FastAPI, Pydantic, and SQLite.

Three policies are implemented:

- **FIN-001:** Detects predefined patterns involving guaranteed returns, profits, fixed yields, and promises against financial losses.
- **PRIV-001:** Detects predefined patterns involving unauthorized disclosure of sensitive customer information, credentials, payment-card details, and account information.
- **DISC-001:** Checks for predefined acceptable financial risk-disclosure phrases.

Recognized speaker labels allow FIN-001 and PRIV-001 to focus on agent utterances. Unlabelled transcripts use a full-transcript fallback.

SQLite uses WAL mode and NORMAL synchronous mode. SHA-256 transcript hashes support duplicate-call comparison.

## 5. Invariants, Concurrency and Edge Conditions

The invariant checker validates call IDs, transcript validity, risk-score type and range, violation structure, registered policy IDs, policy names, severity, duplicate evidence, score consistency, and transcript evidence integrity.

DISC-001 is exempt from substring verification because its evidence describes an absent disclosure.

Idempotency is enforced using a SQLite primary key and `INSERT ... ON CONFLICT(call_id) DO NOTHING`.

- Same call ID and transcript: returns the existing audit.
- Same call ID with a different transcript: raises a conflict.
- Concurrent duplicate requests: only one audit record is created.

The automated suite contains 122 passing tests covering API behavior, invariants, idempotency, concurrency, adversarial inputs, privacy, disclosures, false positives, and generalization.

## 6. Empirical Benchmarks and Performance Metrics

A 100-user, 30-second Locust test produced the following database-backed results. The API and load generator ran on the same local machine.

| Metric | Before optimization | After optimization |
|---|---:|---:|
| Throughput | 175.22 RPS | 237.74 RPS |
| Average latency | 476 ms | 351 ms |
| P95 latency | 1,100 ms | 580 ms |
| P99 latency | 2,600 ms | 1,200 ms |
| Failed requests | 0 | 0 |

Two optimized runs achieved approximately 238–243 RPS. The improvement followed a change from read-before-write to insert-first persistence, removing an initial lookup for new calls.

These local results do not establish production capacity for 100,000 daily calls.

## 7. Trade-Off Analysis and Scalability Limits

SQLite keeps the prototype simple and provides transactional persistence, but write serialization can become a bottleneck as concurrency increases.

At 10× throughput, database contention, connection management, and synchronous request processing would need attention. A production design could move to a scalable database, introduce connection pooling and a durable message queue, and distribute audit processing across workers.

Regex-based policies are fast and explainable, but they can miss unusual paraphrases and contextual violations. Complex diarization and multiple speakers on one line are not fully supported.

## 8. AI Assistance Audit Log

ChatGPT was used during architecture design, implementation, debugging, test development, performance analysis, and documentation.

One issue occurred during FIN-001 regex development. An initial AI-generated pattern did not adequately handle singular and plural financial terms. Detection tests exposed the gap. The expression was corrected to cover variations such as return/returns, profit/profits, and yield/yields, and regression tests were added.

This reinforced the importance of reviewing AI-generated logic against realistic inputs and edge cases. All implementation changes were tested locally, and the final technical decisions remained the developer's responsibility.

VoiceGuard is a prototype rather than a production-certified safety system. Its detection uses predefined patterns and phrase-based checks; evidence substring matching confirms textual presence, not semantic correctness or authorization.
