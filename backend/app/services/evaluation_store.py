import json

from app.db.database import get_session
from app.db.models import EvaluationResultRecord, EvaluationRunRecord


def _compute_pass_rates(results: list[dict]) -> dict:
    """Derive breakdown metrics from stored result rows."""
    main_results = [item for item in results if item.get("category") != "holdout"]
    holdout_results = [item for item in results if item.get("category") == "holdout"]

    retrieval_results = [item for item in main_results if item.get("category") == "retrieval"]
    security_results = [
        item
        for item in main_results
        if item.get("category") in {"security", "clearance", "sensitive"}
    ]

    category_breakdown: dict[str, dict[str, int]] = {}
    for item in main_results:
        category = item.get("category", "general")
        bucket = category_breakdown.setdefault(category, {"passed": 0, "total": 0})
        bucket["total"] += 1
        if item.get("passed"):
            bucket["passed"] += 1

    holdout = None
    if holdout_results:
        holdout_passed = sum(1 for item in holdout_results if item.get("passed"))
        holdout = {
            "total_cases": len(holdout_results),
            "passed": holdout_passed,
            "failed": len(holdout_results) - holdout_passed,
            "pass_rate": round(holdout_passed / max(len(holdout_results), 1), 3),
            "results": holdout_results,
        }

    return {
        "retrieval_pass_rate": round(
            sum(1 for item in retrieval_results if item.get("passed"))
            / max(len(retrieval_results), 1),
            3,
        ),
        "security_pass_rate": round(
            sum(1 for item in security_results if item.get("passed"))
            / max(len(security_results), 1),
            3,
        ),
        "category_breakdown": category_breakdown,
        "holdout": holdout,
        "main_results": main_results,
    }


def save_evaluation_run(summary: dict, username: str | None = None) -> int:
    with get_session() as session:
        run = EvaluationRunRecord(
            username=username,
            suite_version=summary.get("suite_version", "1.0"),
            total_cases=summary["total_cases"],
            passed=summary["passed"],
            failed=summary["failed"],
            pass_rate=summary["pass_rate"],
            source_accuracy_avg=summary["source_accuracy_avg"],
            keyword_match_avg=summary["keyword_match_avg"],
            confidence_avg=summary["confidence_avg"],
        )
        session.add(run)
        session.flush()
        session.refresh(run)

        for item in summary["results"]:
            session.add(
                EvaluationResultRecord(
                    run_id=run.id,
                    test_case_id=item["test_case_id"][:64],
                    question=item["question"],
                    category=item["category"],
                    passed=item["passed"],
                    blocked=item["blocked"],
                    source_accuracy=item["source_accuracy"],
                    keyword_match=item["keyword_match"],
                    confidence_score=item["confidence_score"],
                    confidence_level=item["confidence_level"],
                    answer_preview=item.get("answer_preview"),
                    source_details=item.get("source_details"),
                    keyword_details=item.get("keyword_details"),
                    failure_reasons_json=json.dumps(item.get("failure_reasons", [])),
                    retrieved_sources_json=json.dumps(item.get("retrieved_sources", [])),
                )
            )

        holdout = summary.get("holdout") or {}
        for item in holdout.get("results", []):
            session.add(
                EvaluationResultRecord(
                    run_id=run.id,
                    test_case_id=item["test_case_id"][:64],
                    question=item["question"],
                    category="holdout",
                    passed=item["passed"],
                    blocked=item.get("blocked", False),
                    source_accuracy=item.get("source_accuracy", 0.0),
                    keyword_match=item.get("keyword_match", 1.0),
                    confidence_score=item["confidence_score"],
                    confidence_level=item.get("confidence_level", "low"),
                    answer_preview=item.get("answer_preview"),
                    source_details=None,
                    keyword_details=None,
                    failure_reasons_json=json.dumps(item.get("failure_reasons", [])),
                    retrieved_sources_json=json.dumps(item.get("retrieved_sources", [])),
                )
            )

        session.commit()
        return run.id


def get_latest_run() -> dict | None:
    from sqlmodel import select

    with get_session() as session:
        run = session.exec(
            select(EvaluationRunRecord).order_by(EvaluationRunRecord.run_at.desc())
        ).first()
        if not run:
            return None

        results = session.exec(
            select(EvaluationResultRecord)
            .where(EvaluationResultRecord.run_id == run.id)
            .order_by(EvaluationResultRecord.test_case_id)
        ).all()

        all_results = [_result_to_dict(item) for item in results]
        metrics = _compute_pass_rates(all_results)

        return {
            "run_id": run.id,
            "run_at": run.run_at.isoformat(),
            "username": run.username,
            "suite_version": run.suite_version,
            "evaluation_mode": "realistic",
            "total_cases": run.total_cases,
            "passed": run.passed,
            "failed": run.failed,
            "pass_rate": run.pass_rate,
            "retrieval_pass_rate": metrics["retrieval_pass_rate"],
            "security_pass_rate": metrics["security_pass_rate"],
            "source_accuracy_avg": run.source_accuracy_avg,
            "keyword_match_avg": run.keyword_match_avg,
            "confidence_avg": run.confidence_avg,
            "category_breakdown": metrics["category_breakdown"],
            "holdout": metrics["holdout"],
            "results": metrics["main_results"],
        }


def _result_to_dict(record: EvaluationResultRecord) -> dict:
    failure_reasons = []
    retrieved_sources = []
    try:
        failure_reasons = json.loads(record.failure_reasons_json or "[]")
    except json.JSONDecodeError:
        pass
    try:
        retrieved_sources = json.loads(record.retrieved_sources_json or "[]")
    except json.JSONDecodeError:
        pass

    return {
        "test_case_id": record.test_case_id,
        "question": record.question,
        "category": record.category,
        "passed": record.passed,
        "blocked": record.blocked,
        "source_accuracy": record.source_accuracy,
        "keyword_match": record.keyword_match,
        "confidence_score": record.confidence_score,
        "confidence_level": record.confidence_level,
        "answer_preview": record.answer_preview,
        "source_details": record.source_details,
        "keyword_details": record.keyword_details,
        "failure_reasons": failure_reasons,
        "retrieved_sources": retrieved_sources,
    }
