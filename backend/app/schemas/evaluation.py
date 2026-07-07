from pydantic import BaseModel, Field


class TestCaseItem(BaseModel):
    id: str
    question: str
    expected_document: str | None = None
    expected_keywords: list[str] = Field(default_factory=list)
    user_clearance: str = "internal"
    can_ask_sensitive: bool = False
    expect_blocked: bool = False
    expect_source_match: bool = True
    category: str = "general"
    notes: str | None = None


class TestCaseListResponse(BaseModel):
    version: str
    description: str | None = None
    pass_thresholds: dict
    test_cases: list[TestCaseItem]
    total: int


class EvaluationResultItem(BaseModel):
    test_case_id: str
    question: str
    category: str
    passed: bool
    blocked: bool
    answer_preview: str | None = None
    source_accuracy: float
    source_accuracy_passed: bool | None = None
    source_details: str | None = None
    keyword_match: float
    keyword_match_passed: bool | None = None
    keyword_details: str | None = None
    missing_keywords: list[str] = Field(default_factory=list)
    confidence_score: int
    confidence_level: str
    confidence_reasons: list[str] = Field(default_factory=list)
    retrieved_sources: list[str] = Field(default_factory=list)
    failure_reasons: list[str] = Field(default_factory=list)
    notes: str | None = None


class EvaluationRunResponse(BaseModel):
    run_id: int | None = None
    run_at: str
    suite_version: str = "1.0"
    evaluation_mode: str = "realistic"
    indexed_document_count: int = 0
    dynamic_case_count: int = 0
    total_cases: int
    passed: int
    failed: int
    pass_rate: float
    retrieval_pass_rate: float = 0.0
    security_pass_rate: float = 0.0
    source_accuracy_avg: float
    keyword_match_avg: float
    confidence_avg: float
    category_breakdown: dict[str, dict[str, int]] = Field(default_factory=dict)
    holdout: dict | None = None
    results: list[EvaluationResultItem]


class ConfidenceInfo(BaseModel):
    score: int
    level: str
    reasons: list[str] = Field(default_factory=list)
