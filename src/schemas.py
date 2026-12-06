from pydantic import BaseModel, Field
from typing import Literal

Severity = Literal["low", "medium", "high", "critical"]

class AnalyzeRequest(BaseModel):
    call_id: str = Field(min_length=1, max_length=100)
    transcript: str = Field(min_length=1)

class Violation(BaseModel):
    policy_id: str
    policy_name: str
    severity: Severity
    evidence: str
    explanation: str

class AnalyzeResponse(BaseModel):
    call_id: str
    status: Literal["completed"]
    risk_score: int = Field(ge=0, le=100)
    violations: list[Violation]
    audit_created: bool
