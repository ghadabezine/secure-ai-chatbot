from typing import Any
from pydantic import BaseModel


class AuditEvent(BaseModel):
    timestamp: str
    event_type: str
    message_preview: str
    risk_level: str
    blocked: bool
    reason: str
    category: str
    username: str | None = None


class AuditSummaryResponse(BaseModel):
    total_questions: int
    blocked_requests: int
    risk_breakdown: dict[str, int]
    category_breakdown: dict[str, int]
    recent_events: list[AuditEvent]