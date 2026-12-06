
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from src.schemas import AnalyzeRequest, AnalyzeResponse
from src.safety.rule_engine import analyze_transcript
from src.audit.store import (
    initialize_db,
    save_or_get_audit,
    DuplicateCallConflict,
)
import os
import logging
import time
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
logger = logging.getLogger("voiceguard.performance")

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_db()
    yield


app = FastAPI(
    title="VoiceGuard API",
    description="AI Voice Agent Safety Auditing Platform",
    version="0.2.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "ok"}



@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):
    request_start = time.perf_counter()

    if not request.transcript.strip():
        raise HTTPException(
            status_code=422,
            detail="Transcript cannot be empty"
        )

    # 1. Rule-engine timing
    analyzer_start = time.perf_counter()
    result = analyze_transcript(request.transcript)
    analyzer_ms = (time.perf_counter() - analyzer_start) * 1000

    # 2. Audit persistence timing
    persistence_start = time.perf_counter()

    try:
        audit, created = save_or_get_audit(
            call_id=request.call_id,
            transcript=request.transcript,
            result=result,
        )
    except DuplicateCallConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    persistence_ms = (time.perf_counter() - persistence_start) * 1000

    # 3. Total API processing time
    total_ms = (time.perf_counter() - request_start) * 1000

    logger.info(
        "API_PERFORMANCE call_id=%s analyzer_ms=%.3f "
        "persistence_ms=%.3f total_ms=%.3f audit_created=%s",
        request.call_id,
        analyzer_ms,
        persistence_ms,
        total_ms,
        created,
    )

    return AnalyzeResponse(
        call_id=audit["call_id"],
        status=audit["status"],
        risk_score=audit["risk_score"],
        violations=audit["violations"],
        audit_created=created,
    )


# Benchmark-only endpoint. Disabled by default.
if os.getenv("VOICEGUARD_ENABLE_BENCHMARK_ENDPOINT") == "1":

    @app.post("/benchmark/analyze")
    def benchmark_analyze(request: AnalyzeRequest):
        if not request.transcript.strip():
            raise HTTPException(
                status_code=422,
                detail="Transcript cannot be empty"
            )

        result = analyze_transcript(request.transcript)

        return AnalyzeResponse(
            call_id=request.call_id,
            status="completed",
            risk_score=result["risk_score"],
            violations=result["violations"],
            audit_created=False,
        )