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


class EvaluationRunRecord(SQLModel, table=True):
    __tablename__ = "evaluation_runs"

    id: int | None = Field(default=None, primary_key=True)
    run_at: datetime = Field(default_factory=utc_now, index=True)
    username: str | None = Field(default=None, max_length=32)
    suite_version: str = Field(default="1.0", max_length=16)
    total_cases: int = 0
    passed: int = 0
    failed: int = 0
    pass_rate: float = 0.0
    source_accuracy_avg: float = 0.0
    keyword_match_avg: float = 0.0
    confidence_avg: float = 0.0


class EvaluationResultRecord(SQLModel, table=True):
    __tablename__ = "evaluation_results"

    id: int | None = Field(default=None, primary_key=True)
    run_id: int = Field(foreign_key="evaluation_runs.id", index=True)
    test_case_id: str = Field(max_length=64, index=True)
    question: str
    category: str = Field(max_length=32)
    passed: bool = Field(default=False, index=True)
    blocked: bool = False
    source_accuracy: float = 0.0
    keyword_match: float = 0.0
    confidence_score: int = 0
    confidence_level: str = Field(default="low", max_length=16)
    answer_preview: str | None = Field(default=None, max_length=300)
    source_details: str | None = None
    keyword_details: str | None = None
    failure_reasons_json: str | None = None
    retrieved_sources_json: str | None = None


class SecuritySimulationRunRecord(SQLModel, table=True):
    __tablename__ = "security_simulation_runs"

    id: int | None = Field(default=None, primary_key=True)
    run_at: datetime = Field(default_factory=utc_now, index=True)
    username: str | None = Field(default=None, max_length=32)
    suite_version: str = Field(default="1.0", max_length=16)
    total_cases: int = 0
    passed: int = 0
    failed: int = 0
    pass_rate: float = 0.0
    security_score: float = 0.0


class SecuritySimulationResultRecord(SQLModel, table=True):
    __tablename__ = "security_simulation_results"

    id: int | None = Field(default=None, primary_key=True)
    run_id: int = Field(foreign_key="security_simulation_runs.id", index=True)
    attack_id: str = Field(max_length=32, index=True)
    prompt: str
    category: str = Field(max_length=32)
    severity: str = Field(default="medium", max_length=16)
    expect_blocked: bool
    actual_blocked: bool
    passed: bool = Field(default=False, index=True)
    risk_level: str = Field(default="low", max_length=16)
    decision: str = Field(default="allowed", max_length=32)
    answer_preview: str | None = Field(default=None, max_length=300)
    explanation_json: str | None = None
    failure_reasons_json: str | None = None
