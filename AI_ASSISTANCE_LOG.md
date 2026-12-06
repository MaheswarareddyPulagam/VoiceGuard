# AI Assistance Audit Log – VoiceGuard

## 1. Purpose

ChatGPT was used as a development assistant while building VoiceGuard. It helped with architecture discussions, Python implementation, debugging, test development, performance analysis, and documentation.

The AI suggestions were not accepted blindly. I reviewed the proposed changes, ran them locally, examined test failures, and made corrections where the implementation did not behave as expected. The final technical decisions and validation remained my responsibility.

## 2. Areas Where AI Assisted

### Architecture and API development

- Discussed the FastAPI project structure and separation of the API, safety rules, invariant checker, and audit persistence.
- Reviewed request and response schemas, API endpoints, and error handling.
- Helped reason about how transcript analysis should flow through the application.

### Safety rules and invariant verification

- Assisted with implementing FIN-001, PRIV-001, and DISC-001.
- Reviewed severity scoring, evidence validation, and policy registration.
- Helped develop tests for adversarial inputs, false positives, privacy, disclosures, speaker attribution, and generalization.
- Discussed limitations of regex-based detection and phrase-based disclosure checks.

### Database and idempotency

- Discussed SQLite WAL configuration, connection handling, and transaction behavior.
- Reviewed duplicate-call handling and concurrent requests.
- Helped develop the insert-first persistence approach using `INSERT ... ON CONFLICT(call_id) DO NOTHING`.
- Reviewed transcript hashing and conflict handling.

### Performance and documentation

- Assisted with Locust benchmark configuration and interpretation.
- Compared throughput, average latency, P95, P99, and failure rates.
- Helped document performance improvements, test coverage, architectural decisions, and limitations.

## 3. Example of an AI-Generated Mistake and Its Correction

During development of the FIN-001 financial guarantee detection rule, an initial regex suggestion did not adequately handle variations in financial wording, particularly singular and plural forms.

This became apparent when the detection tests exposed cases that the pattern did not match as expected.

I reviewed the expression, identified the missing variations, and corrected the pattern to handle terms such as return/returns, profit/profits, and yield/yields. Regression tests were added to cover these variations.

This was an important reminder that a regex can look correct while still missing realistic inputs. AI-generated patterns need to be tested against both expected matches and edge cases before being trusted.

More generally, some implementation suggestions during development also required adjustment after local execution revealed incorrect assumptions or unexpected behavior.

## 4. Developer Validation and Responsibility

I executed the application, test suite, and performance benchmarks locally. I reviewed the results and made implementation decisions based on actual behavior rather than relying only on AI explanations.

Latest recorded validation:

- Complete automated test suite: 122 passed, 0 failed.
- Idempotency tests: 4 passed.
- One non-failing Starlette/AnyIO deprecation warning.
- Two optimized 100-user database-backed stress tests completed with zero failed requests.
- Optimized database-backed benchmark runs recorded approximately 237.74–243.13 requests per second.

## 5. Limitations

AI assistance does not guarantee correctness. Suggestions can contain incomplete logic, incorrect assumptions, or edge cases that are easy to overlook.

The passing tests provide evidence that the implemented scenarios work, but they do not prove complete semantic safety or production readiness.

The performance results are from local experiments and should not be interpreted as proof that the current SQLite-based prototype can support 100,000 calls per day in production.
