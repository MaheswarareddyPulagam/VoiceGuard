# VoiceGuard

**AI Voice Agent Safety & Invariant Verification**

VoiceGuard is a lightweight safety-auditing framework for autonomous AI voice-agent conversations. It analyzes transcripts, detects predefined policy violations, validates analyzer results against system invariants, calculates risk scores, and stores auditable results.

The project focuses on deterministic, explainable checks that can be tested and reproduced.

## Key Features

VoiceGuard currently implements three safety policies:

| Policy | Purpose |
|---|---|
| FIN-001 | Detects predefined patterns involving guaranteed financial returns, profits, yields, and promises against investment losses. |
| PRIV-001 | Detects potential unauthorized disclosure of customer information, credentials, account details, and payment information. |
| DISC-001 | Checks for required financial risk-disclosure phrases. |

Other capabilities include:

- Transcript validation and invariant checking.
- Risk scoring based on violation severity.
- SQLite audit persistence.
- SHA-256 transcript hashing.
- Idempotent call processing.
- Duplicate call ID conflict detection.
- Automated tests for adversarial inputs, false positives, privacy, and generalization.

## Architecture

The application uses:

- **Python 3.11**
- **FastAPI** for HTTP APIs.
- **Pydantic** for request and response validation.
- **SQLite** for audit persistence.

### Processing flow

1. Receive a transcript through `POST /analyze`.
2. Validate the incoming request.
3. Apply the registered safety policies.
4. Verify the analyzer output against system invariants.
5. Calculate the risk score.
6. Persist the audit result in SQLite.
7. Return the analysis and audit status.

## Project Structure

```text
voiceguard/
├── src/
│   ├── main.py
│   ├── schemas.py
│   ├── safety/
│   │   ├── rule_engine.py
│   │   └── invariant_checker.py
│   ├── audit/
│   │   └── store.py
│   └── scripts/
├── tests/
├── requirements.txt
├── Dockerfile
├── locustfile.py
├── BENCHMARK_RESULTS.md
├── SUBMISSION.md
└── AI_ASSISTANCE_LOG.md
```

## Run Locally

Python 3.11 is recommended.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
uvicorn src.main:app --host 127.0.0.1 --port 8000
```

Open the interactive API documentation:

**http://127.0.0.1:8000/docs**

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks application health. |
| POST | `/analyze` | Analyzes a transcript and stores its audit result. |

The benchmark-only `/benchmark/analyze` endpoint is disabled by default. It can be enabled with:

```powershell
$env:VOICEGUARD_ENABLE_BENCHMARK_ENDPOINT = "1"
```

Then restart the application.

## Run Tests

Run the complete automated test suite:

```bash
python -m pytest -q
```

The current development version has **134 passing tests** covering API behavior, invariants, idempotency, adversarial inputs, privacy, disclosures, false positives, and generalization.

## Docker

Build the image:

```bash
docker build -t voiceguard .
```

Run the container:

```bash
docker run -p 8000:8000 voiceguard
```

The API documentation will be available at:

**http://127.0.0.1:8000/docs**

Note: SQLite data inside the container is ephemeral unless a persistent volume is configured.

## Performance

Database-backed load tests and analyzer benchmarks are documented in `BENCHMARK_RESULTS.md`.

The measured local database-backed benchmark reached approximately 238–243 requests per second in optimized runs, with zero failed requests in the reported tests.

These results are prototype measurements, not a guarantee of production capacity.

## Limitations

- Safety detection relies on predefined regex patterns and phrase matching.
- Unusual paraphrases and complex contextual violations may not be detected.
- Speaker attribution depends on recognized transcript labels.
- Complex diarization and multiple speakers on one line are not fully supported.
- SQLite write contention may limit scalability under heavier concurrent workloads.

VoiceGuard is a prototype for safety auditing and invariant verification, not a production-certified safety system.
