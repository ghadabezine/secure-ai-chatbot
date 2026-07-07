from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class SourceItem(BaseModel):
    source: str
    chunk_number: int | str
    page_number: int | None = None
    classification: str | None = None
    distance: float | None = None


class ChatResponse(BaseModel):
    message_id: str
    answer: str
    timestamp: str
    risk_level: str = "low"
    blocked: bool = False
    security_reasons: list[str] = Field(default_factory=list)
    sources: list[SourceItem] = Field(default_factory=list)
    confidence_score: int = 0
    confidence_level: str = "none"
    confidence_reasons: list[str] = Field(default_factory=list)
    explanation: dict | None = None
