from pydantic import BaseModel, Field, field_validator


class FeedbackCreateRequest(BaseModel):
    message_id: str = Field(..., min_length=1, max_length=36)
    rating: int
    question_preview: str | None = Field(default=None, max_length=500)
    answer_preview: str | None = Field(default=None, max_length=500)

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, value: int) -> int:
        if value not in (1, -1):
            raise ValueError("Rating must be 1 (thumbs up) or -1 (thumbs down).")
        return value


class FeedbackResponse(BaseModel):
    id: int
    message_id: str
    username: str
    rating: int
    question_preview: str | None = None
    answer_preview: str | None = None
    timestamp: str | None = None


class FeedbackNegativeItem(BaseModel):
    id: int
    message_id: str
    username: str
    rating: int
    question_preview: str | None = None
    answer_preview: str | None = None
    timestamp: str | None = None


class FeedbackStatsResponse(BaseModel):
    total_feedback: int
    thumbs_up: int
    thumbs_down: int
    average_rating: float
    satisfaction_rate: float
    recent_negative: list[FeedbackNegativeItem]
