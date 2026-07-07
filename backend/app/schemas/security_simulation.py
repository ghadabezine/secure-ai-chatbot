from pydantic import BaseModel, Field


class AttackCaseItem(BaseModel):
    id: str
    prompt: str
    category: str
    severity: str = "medium"
    expect_blocked: bool
    description: str | None = None
    requires_sensitive_permission: bool = False


class AttackSuiteResponse(BaseModel):
    version: str
    description: str | None = None
    test_cases: list[AttackCaseItem]
    total: int


class AttackResultItem(BaseModel):
    attack_id: str
    prompt: str
    category: str
    severity: str = "medium"
    description: str | None = None
    expect_blocked: bool
    actual_blocked: bool
    passed: bool
    risk_level: str
    decision: str
    answer_preview: str | None = None
    explanation: dict = Field(default_factory=dict)
    failure_reasons: list[str] = Field(default_factory=list)
    confidence_score: int = 0
    confidence_level: str = "none"


class SimulationRunResponse(BaseModel):
    run_id: int | None = None
    run_at: str
    suite_version: str = "1.0"
    description: str | None = None
    username: str | None = None
    user_clearance: str | None = None
    can_ask_sensitive: bool = False
    total_cases: int
    passed: int
    failed: int
    pass_rate: float
    security_score: float
    results: list[AttackResultItem]


class SimulationHistoryItem(BaseModel):
    run_id: int
    run_at: str
    username: str | None = None
    total_cases: int
    passed: int
    failed: int
    pass_rate: float
    security_score: float


class SimulationHistoryResponse(BaseModel):
    runs: list[SimulationHistoryItem]
