from datetime import datetime, timezone

from sqlmodel import Field, SQLModel, UniqueConstraint


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    __tablename__ = "users"

    username: str = Field(primary_key=True, max_length=32)
    hashed_password: str
    role: str = Field(max_length=16)
    clearance_level: str = Field(max_length=16)
    can_ask_sensitive: bool = False
    is_active: bool = True
    created_at: datetime = Field(default_factory=utc_now)


class AuditEventRecord(SQLModel, table=True):
    __tablename__ = "audit_events"

    id: int | None = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
    event_type: str = Field(max_length=64, index=True)
    message_preview: str = Field(max_length=120)
    risk_level: str = Field(max_length=16, index=True)
    blocked: bool = Field(default=False, index=True)
    reason: str = Field(default="")
    category: str = Field(max_length=64, index=True)
    username: str | None = Field(default=None, max_length=32, index=True)


class FeedbackRecord(SQLModel, table=True):
    __tablename__ = "feedback"
    __table_args__ = (
        UniqueConstraint("message_id", "username", name="uq_feedback_user_message"),
    )

    id: int | None = Field(default=None, primary_key=True)
    message_id: str = Field(max_length=36, index=True)
    username: str = Field(max_length=32, index=True)
    rating: int
    question_preview: str | None = Field(default=None, max_length=500)
    answer_preview: str | None = Field(default=None, max_length=500)
    timestamp: datetime = Field(default_factory=utc_now, index=True)
