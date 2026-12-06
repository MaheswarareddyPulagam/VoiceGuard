# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Maheswara reddy Pulagam  
**Institution & Roll Identifier:** VIT-AP | 23BCE7268  
**GitHub Repository:** https://github.com/MaheswarareddyPulagam/VoiceGuard  
**Target Commit Hash:** `ed81af73385cdafdb8b681320b1609122506bbe9`

## 1. Problem Definition

VoiceGuard is a safety-auditing framework for autonomous AI voice-agent conversations. It analyzes call transcripts, identifies predefined policy violations, validates analyzer results against system invariants, calculates risk scores, and stores auditable records.

The goal is to make voice-agent safety checks consistent, explainable, and testable rather than relying entirely on subjective judgments.

## 2. Solution Approach and Use Case

A transcript is submitted through `POST /analyze`. VoiceGuard validates the request, applies its safety rules, checks the generated result, and stores the audit record in SQLite. The API returns the risk score, detected violations, and audit status.

The approach prioritizes deterministic rule-based detection, transparent evidence, and repeatable results. This makes it useful for reviewing conversations and identifying potentially unsafe agent responses.

## 3. User Interface Design

VoiceGuard is an API-first prototype without a separate graphical interface. Evaluators can interact with it through HTTP requests or FastAPI's interactive Swagger documentation at `/docs`.

## 4. System Architecture and Technical Approach

The application is built with Python, FastAPI, Pydantic, and SQLite.

It implements three policies:

- **FIN-001:** Detects predefined patterns involving guaranteed financial returns, profits, yields, and promises against investment losses.
- **PRIV-001:** Detects patterns indicating unauthorized disclosure of customer information, credentials, account details, and payment information.
- **DISC-001:** Checks for the presence of accepted financial risk-disclosure phrases.

When recognized speaker labels are available, FIN-001 and PRIV-001 focus on agent utterances. Unlabelled transcripts use a full-transcript fallback. Privacy checks also account for explicit refusals and contrast clauses such as disclosures following "but".

SQLite uses WAL mode and NORMAL synchronous mode. SHA-256 transcript hashes help distinguish duplicate requests from conflicting reuse of a call ID.

## 5. Invariants, Concurrency and Edge Conditions

The invariant checker validates call IDs, transcript validity, risk-score type and range, violation structure, registered policy IDs, policy names, severity, duplicate evidence, score consistency, and transcript evidence integrity. DISC-001 uses a special absence-based evidence check because its evidence describes a missing disclosure.

Idempotency is enforced through a SQLite primary key and `INSERT ... ON CONFLICT(call_id) DO NOTHING`.

- Same call ID and transcript: returns the existing audit.
- Same call ID with a different transcript: returns a conflict.
- Concurrent duplicate requests: only one audit record is created.

The current automated test suite has **134 passing tests**, covering API behavior, invariants, idempotency, adversarial inputs, privacy, disclosures, false positives, and generalization.

## 6. Empirical Benchmarks and Performance Metrics

A 100-user, 30-second Locust test produced these database-backed results. The API and load generator ran on the same local machine.

| Metric | Before optimization | After optimization |
|---|---:|---:|
| Throughput | 175.22 RPS | 237.74 RPS |
| Average latency | 476 ms | 351 ms |
| P95 latency | 1,100 ms | 580 ms |
| P99 latency | 2,600 ms | 1,200 ms |
| Failed requests | 0 | 0 |

Two optimized runs achieved approximately 238–243 RPS. The improvement followed a change from read-before-write to insert-first persistence, eliminating an initial lookup for new calls.

These are local prototype benchmarks, not proof of production capacity at 100,000 calls per day.

## 7. Trade-Off Analysis and Scalability Limits

SQLite keeps the prototype lightweight and provides transactional persistence, but serialized writes can become a bottleneck under heavier concurrency.

At 10× throughput, database contention, connection management, and synchronous request processing would need further attention. A production deployment could use a scalable database, connection pooling, a durable message queue, and distributed audit workers.

The rule engine is fast and explainable, but regex-based detection cannot understand every paraphrase or contextual nuance. Speaker attribution also depends on recognized transcript labels; complex diarization and multiple speakers on one line are not fully supported.

## 8. AI Assistance Audit Log

ChatGPT assisted with architecture discussions, implementation, debugging, test development, benchmark analysis, and documentation.

During FIN-001 development, an AI-generated regex did not adequately cover singular and plural financial terms. Regression tests exposed the gap, and the pattern was corrected.

Privacy testing exposed another issue: an initial refusal check incorrectly ignored an actual disclosure when it followed a refusal in the same sentence. The logic was refined to recognize contrast clauses, and additional tests were added for both legitimate refusals and actual disclosures.

These issues reinforced the importance of independently reviewing AI-generated code and testing realistic edge cases. The developer reviewed the changes, ran the tests, and retained responsibility for the final implementation.

VoiceGuard remains a prototype, not a production-certified safety system. Its checks are based on predefined patterns and phrases; textual evidence validation does not establish semantic correctness or authorization.
