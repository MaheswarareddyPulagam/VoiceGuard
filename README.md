# VoiceGuard

AI Voice Agent Safety & Invariant Verification prototype.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app
```

Open the API documentation locally at http://127.0.0.1:8000/docs after starting the server.

## Run tests

```bash
pytest -q
```

## Current MVP scope

- Accept a transcript and call identifier.
- Apply deterministic safety policies.
- Return severity, evidence, and risk score.
- Persist one audit result per call identifier.
- Verify core invariants.

This is a prototype. It does not claim production readiness or validated detection accuracy.
