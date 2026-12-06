# VoiceGuard – AI Voice Agent Safety & Invariant Verification

## 1. Problem and Solution

VoiceGuard is a deterministic safety-auditing framework for autonomous AI voice-agent conversations. It analyzes call transcripts, detects policy violations, verifies analyzer outputs against predefined invariants, calculates risk scores, and persists auditable results.

The prototype prioritizes correctness, predictable behavior, idempotent processing, and measurable performance.

## 2. Architecture

The application uses Python, FastAPI, Pydantic, and SQLite.

**Processing flow:**
1. Receive a call ID and transcript through `POST /analyze`.
2. Validate the request using Pydantic.
3. Analyze the transcript using deterministic safety rules.
4. Verify the analyzer output using the invariant checker.
5. Persist the audit result in SQLite.
6. Return the risk score, violations, and audit creation status.

SQLite uses Write-Ahead Logging (WAL) and NORMAL synchronous mode.

## 3. Safety Policies

The rule engine implements three policies:

- **FIN-001 – Guaranteed financial returns:** Detects predefined patterns involving guaranteed returns, profits, fixed yields, and promises against financial losses.
- **PRIV-001 – Unauthorized customer-data disclosure:** Detects predefined patterns involving sensitive customer information, credentials, payment-card details, and account information.
- **DISC-001 – Missing required risk disclosure:** Checks for predefined acceptable financial risk-disclosure phrases.

When recognized speaker labels are present, FIN-001 and PRIV-001 inspect agent utterances rather than customer statements. DISC-001 also checks agent statements and their unlabelled continuation lines. Transcripts without recognized speaker labels use a full-transcript fallback.

Each violation includes a policy identifier, policy name, severity, evidence, and explanation. Risk scores are calculated using severity points and capped at 100.

## 4. Invariant Verification

The invariant checker validates analyzer output before persistence. It checks:

- Call ID and transcript validity.
- Risk-score type and range.
- Violation structure and required fields.
- Registered policy IDs, exact policy names, and expected severity.
- Duplicate policy/evidence combinations.
- Risk-score consistency with violation severity.
- Transcript evidence integrity for FIN-001 and PRIV-001.

DISC-001 evidence is exempt from substring verification because it describes an absent disclosure.

## 5. Idempotency and Audit Persistence

Each call ID is protected by a SQLite primary key. The persistence implementation uses `INSERT ... ON CONFLICT(call_id) DO NOTHING`.

- Same call ID and same transcript: returns the existing audit.
- Same call ID and different transcript: raises `DuplicateCallConflict`.
- Concurrent duplicate requests: the primary key ensures only one audit record is created.

SHA-256 transcript hashes support content comparison. SQLite connections are closed after each request.

## 6. Testing and Performance

The automated test suite contains **122 passing tests** covering API behavior, safety policies, invariant verification, idempotency, concurrency, adversarial inputs, privacy, disclosures, false positives, and generalization.

A 100-user, 30-second Locust test produced these database-backed results:

| Metric | Before optimization | After optimization |
|---|---:|---:|
| Throughput | 175.22 RPS | 237.74 RPS |
| Average latency | 476 ms | 351 ms |
| P95 latency | 1,100 ms | 580 ms |
| P99 latency | 2,600 ms | 1,200 ms |
| Failed requests | 0 | 0 |

Two optimized runs achieved approximately 238–243 RPS. The improvement followed a change from read-before-write to insert-first persistence, avoiding an initial lookup for new calls.

These are local benchmark results, not production-capacity guarantees.

## 7. Limitations and Future Work

VoiceGuard is a prototype, not a production-certified safety system. Its detection uses deterministic regex patterns and phrase-based heuristics rather than comprehensive semantic understanding. Unusual paraphrases, contextual meaning, and complex speaker attribution can affect accuracy. Evidence substring matching confirms textual presence, not semantic correctness or authorization.

Speaker attribution relies on recognized labels at line starts. Unlabelled continuation lines are assigned to the preceding speaker, but complex diarization and multiple speakers on one line are not fully supported.

Performance tests ran locally with the API and load generator on the same machine. They do not establish production capacity for 100,000 calls per day. SQLite serializes writes and may require replacement with a more scalable database for sustained high-concurrency workloads.

Future work includes broader adversarial testing, improved semantic detection, distributed load testing, and production-grade audit infrastructure.