from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class SourceItem(BaseModel):
    source: str
    chunk_number: int | str
    page_number: int | None = None


class ChatResponse(BaseModel):
    answer: str
    timestamp: str
    risk_level: str | None = None
    sources: list[SourceItem]
