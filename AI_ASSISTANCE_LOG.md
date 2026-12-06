# AI Assistance Audit Log – VoiceGuard

## 1. Purpose

AI assistance was used as a development aid during the design, implementation, debugging, testing, performance optimization, and documentation of VoiceGuard.

The developer reviewed suggestions, made implementation decisions, executed commands locally, inspected outputs, and validated changes through automated tests and benchmarks. AI-generated suggestions were not treated as proof of correctness.

## 2. Areas of AI Assistance

### Architecture and implementation
- Discussed the FastAPI application structure and separation of safety rules, invariant verification, and audit persistence.
- Reviewed request and response schemas and API implementation.
- Discussed API behavior, error handling, and endpoint design.

### Safety and invariant verification
- Assisted with deterministic policy detection for financial guarantees, customer-data disclosure, and missing risk disclosures.
- Reviewed severity scoring, evidence validation, policy registration, and duplicate violation checks.
- Helped develop and refine tests for adversarial inputs, false positives, speaker attribution, disclosures, and generalization.
- Reviewed limitations of regex-based detection and phrase-based disclosure checks.

### Audit persistence and idempotency
- Reviewed SQLite WAL configuration, connection handling, and transaction behavior.
- Examined duplicate call handling and concurrent requests.
- Proposed an insert-first persistence optimization using SQLite `ON CONFLICT(call_id) DO NOTHING`.
- Discussed SHA-256 transcript hashing and conflict handling.
- The developer applied and tested the persistence changes.

### Performance evaluation
- Assisted with Locust benchmark configuration and interpretation.
- Reviewed database-backed and analyzer-only benchmark results.
- Compared throughput, average latency, P95, P99, and failure rates.
- Helped document benchmark methodology, optimization results, and limitations.

### Documentation
- Assisted in preparing project documentation, benchmark results, submission content, and this AI assistance audit log.

## 3. Developer Validation and Responsibility

The developer executed implementation, test, and benchmark commands locally, reviewed the resulting code, and retained responsibility for technical decisions.

Latest recorded validation:
- Idempotency tests: 4 passed.
- Complete automated test suite: 122 passed, 0 failed.
- One non-failing Starlette/AnyIO deprecation warning.
- Two optimized 100-user database-backed stress tests completed with zero failed requests.

The optimized database-backed benchmark runs recorded approximately 237.74–243.13 requests per second.

## 4. Review of AI-Generated Suggestions

AI-generated code and recommendations were treated as proposals rather than verified solutions. Implementation issues were investigated through test failures, code inspection, and subsequent validation.

Any specific example of an incorrect AI-generated suggestion should be documented with the original issue, its correction, and the test evidence confirming the correction.

## 5. Limitations

AI assistance may produce incomplete, incorrect, or overly broad suggestions. The developer reviewed and tested implementation changes, but the passing test suite does not prove complete semantic safety or production readiness.

Benchmark results represent local experiments and do not establish production capacity for 100,000 calls per day.