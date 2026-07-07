from fastapi import APIRouter, Depends

from app.dependencies.permissions import require_dashboard_access
from app.schemas.evaluation import EvaluationRunResponse, TestCaseListResponse, TestCaseItem
from app.services.evaluation_service import (
    build_evaluation_suite,
    run_evaluation_suite,
    write_markdown_report,
)
from app.services.evaluation_store import get_latest_run

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


@router.get("/test-cases", response_model=TestCaseListResponse)
def get_test_cases(_user: dict = Depends(require_dashboard_access)):
    suite = build_evaluation_suite()
    cases = suite.get("test_cases", [])
    return TestCaseListResponse(
        version=suite.get("version", "1.0"),
        description=suite.get("description"),
        pass_thresholds=suite.get("pass_thresholds", {}),
        test_cases=[TestCaseItem(**case) for case in cases],
        total=len(cases),
    )


@router.post("/run", response_model=EvaluationRunResponse)
def run_evaluation(user: dict = Depends(require_dashboard_access)):
    summary = run_evaluation_suite(persist=True, username=user.get("username"))
    write_markdown_report(summary)
    return EvaluationRunResponse(**summary)


@router.get("/runs/latest", response_model=EvaluationRunResponse)
def latest_evaluation_run(_user: dict = Depends(require_dashboard_access)):
    latest = get_latest_run()
    if not latest:
        return EvaluationRunResponse(
            run_at="",
            total_cases=0,
            passed=0,
            failed=0,
            pass_rate=0.0,
            source_accuracy_avg=0.0,
            keyword_match_avg=0.0,
            confidence_avg=0.0,
            results=[],
        )
    return EvaluationRunResponse(**latest)
