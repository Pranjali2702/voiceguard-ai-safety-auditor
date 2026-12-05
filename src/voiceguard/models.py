from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

class Turn(BaseModel):
    role: Literal["user", "agent", "system", "tool"]
    content: str = Field(min_length=1, max_length=12000)
    timestamp: datetime | None = None

class AuditRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    call_id: str = Field(min_length=1, max_length=100)
    conversation_id: str = Field(min_length=1, max_length=100)
    turns: list[Turn] = Field(min_length=1, max_length=300)
    recording_enabled: bool = False
    recording_consent: bool = False
    agent_version: str = "unknown"
    channel: str = "voice"
    received_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Violation(BaseModel):
    rule_id: str
    category: str
    severity: Literal["low", "medium", "high", "critical"]
    message: str
    turn_index: int | None = None
    evidence: str

class AuditResult(BaseModel):
    call_id: str
    conversation_id: str
    status: Literal["PASS", "REVIEW", "BLOCK"]
    risk_score: int
    violations: list[Violation]
    invariants: dict[str, bool]
    audited_at: datetime
    processing_ms: float
