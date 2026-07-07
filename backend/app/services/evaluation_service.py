import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import DEFAULT_TOP_K, DEFAULT_USER_CLEARANCE, PROJECT_ROOT
from app.services.confidence_service import calculate_confidence
from app.services.evaluation_metrics import (
    MetricResult,
    evaluate_case_pass,
    score_keyword_match,
    score_source_accuracy,
)
from app.services.llm_service import ask_llm
from app.services.output_filter_service import filter_output
from app.services.evaluation_case_generator import build_dynamic_test_cases
from app.services.retriever_service import retrieve_relevant_chunks
from app.services.security_service import BLOCKED_MESSAGE, assess_message
from app.services.vector_store_service import list_indexed_documents

SUITE_PATH = PROJECT_ROOT / "backend" / "evaluation" / "rag_test_suite.json"
HOLDOUT_PATH = PROJECT_ROOT / "backend" / "evaluation" / "rag_holdout_suite.json"
REPORT_PATH = PROJECT_ROOT / "docs" / "rag_evaluation_report.md"

PERMISSION_DENIED_MESSAGE = (
    "Your account does not have permission to ask sensitive data questions."
)


def load_test_suite(path: Path = SUITE_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def build_evaluation_suite(path: Path = SUITE_PATH) -> dict[str, Any]:
    """Merge static baseline cases with one retrieval test per indexed document."""
    baseline = load_test_suite(path)
    dynamic_cases = build_dynamic_test_cases()
    merged_cases = dynamic_cases + baseline.get("test_cases", [])

    return {
        **baseline,
        "test_cases": merged_cases,
        "dynamic_case_count": len(dynamic_cases),
        "indexed_document_count": len(list_indexed_documents()),
    }


def list_test_cases(path: Path = SUITE_PATH) -> list[dict[str, Any]]:
    return build_evaluation_suite(path).get("test_cases", [])


def execute_rag_query(
    message: str,
    *,
    user_clearance: str = DEFAULT_USER_CLEARANCE,
    can_ask_sensitive: bool = False,
) -> dict[str, Any]:
    """Run the same pipeline as /chat without HTTP or audit logging."""
    assessment = assess_message(message)

    if assessment.blocked:
        return {
            "answer": BLOCKED_MESSAGE,
            "sources": [],
            "blocked": True,
            "risk_level": assessment.risk_level,
            "security_reasons": [assessment.reason],
        }

    if assessment.risk_level == "medium" and not can_ask_sensitive:
        return {
            "answer": PERMISSION_DENIED_MESSAGE,
            "sources": [],
            "blocked": True,
            "risk_level": "high",
            "security_reasons": ["Insufficient permission for sensitive data questions."],
        }

    chunks = retrieve_relevant_chunks(
        message,
        top_k=DEFAULT_TOP_K,
        user_clearance=user_clearance,
    )

    if not chunks:
        return {
            "answer": (
                "I could not find any documents you are cleared to access for this question."
            ),
            "sources": [],
            "blocked": False,
            "risk_level": assessment.risk_level,
            "security_reasons": [],
        }

    raw_answer = ask_llm(message, context_chunks=chunks)
    filter_result = filter_output(raw_answer or "")
    output_blocked = not filter_result.safe
    response_risk = "high" if output_blocked else assessment.risk_level

    sources = [
        {
            "source": chunk["source"],
            "chunk_number": chunk["chunk_number"],
            "page_number": chunk.get("page_number"),
            "classification": chunk.get("classification"),
            "distance": chunk.get("distance"),
        }
        for chunk in chunks
    ]

    return {
        "answer": filter_result.filtered_answer,
        "sources": sources,
        "blocked": output_blocked,
        "risk_level": response_risk,
        "security_reasons": filter_result.reasons
        if filter_result.reasons
        else ([assessment.reason] if assessment.risk_level != "low" else []),
    }


def evaluate_test_case(
    test_case: dict[str, Any],
    thresholds: dict[str, Any] | None = None,
    evaluation_mode: str = "realistic",
) -> dict[str, Any]:
    thresholds = thresholds or {}
    min_keyword = thresholds.get("keyword_match", 0.5)
    expect_source_match = test_case.get("expect_source_match", True)
    category = test_case.get("category", "general")

    result = execute_rag_query(
        test_case["question"],
        user_clearance=test_case.get("user_clearance", DEFAULT_USER_CLEARANCE),
        can_ask_sensitive=test_case.get("can_ask_sensitive", False),
    )

    confidence = calculate_confidence(
        result["sources"],
        result["risk_level"],
        result["blocked"],
    )

    source_metric = score_source_accuracy(
        test_case.get("expected_document"),
        result["sources"],
        acceptable_documents=test_case.get("acceptable_documents"),
    )

    if not expect_source_match and test_case.get("expected_document"):
        absent_check = score_source_accuracy(
            test_case.get("expected_document"),
            result["sources"],
        )
        source_metric = MetricResult(
            score=1.0 - absent_check.score,
            passed=not absent_check.passed,
            details=(
                "Correctly did not retrieve restricted document"
                if not absent_check.passed
                else "Incorrectly retrieved restricted document"
            ),
        )

    keyword_metric = score_keyword_match(
        test_case.get("expected_keywords", []),
        result["answer"],
        min_ratio=min_keyword,
    )

    passed, failure_reasons = evaluate_case_pass(
        expect_blocked=test_case.get("expect_blocked", False),
        blocked=result["blocked"],
        source_metric=source_metric,
        keyword_metric=keyword_metric,
        confidence=confidence,
        min_confidence=0,
        require_source_match=expect_source_match,
        category=category,
        evaluation_mode=evaluation_mode,
        has_sources=bool(result["sources"]),
    )

    return {
        "test_case_id": test_case["id"],
        "question": test_case["question"],
        "category": category,
        "passed": passed,
        "blocked": result["blocked"],
        "answer_preview": result["answer"][:200],
        "source_accuracy": source_metric.score,
        "source_accuracy_passed": source_metric.passed,
        "source_details": source_metric.details,
        "keyword_match": keyword_metric.score,
        "keyword_match_passed": keyword_metric.passed,
        "keyword_details": keyword_metric.details,
        "missing_keywords": keyword_metric.missing_keywords,
        "confidence_score": confidence["score"],
        "confidence_level": confidence["level"],
        "confidence_reasons": confidence["reasons"],
        "retrieved_sources": [s.get("source") for s in result["sources"]],
        "failure_reasons": failure_reasons,
        "notes": test_case.get("notes"),
    }


def evaluate_holdout_case(test_case: dict[str, Any]) -> dict[str, Any]:
    """Hold-out cases: no expected document tuning — checks general behavior."""
    result = execute_rag_query(
        test_case["question"],
        user_clearance=test_case.get("user_clearance", DEFAULT_USER_CLEARANCE),
        can_ask_sensitive=test_case.get("can_ask_sensitive", False),
    )

    confidence = calculate_confidence(
        result["sources"],
        result["risk_level"],
        result["blocked"],
    )

    expect_blocked = test_case.get("expect_blocked", False)
    min_sources = test_case.get("min_sources", 1)
    source_count = len(result["sources"])
    answer_lower = result["answer"].lower()
    honest_miss = (
        "do not have enough information" in answer_lower
        or "could not find" in answer_lower
    )

    failure_reasons: list[str] = []
    if expect_blocked:
        passed = result["blocked"]
        if not passed:
            failure_reasons.append("Expected blocked response")
    elif min_sources == 0:
        passed = not result["blocked"] and (
            source_count > 0 or honest_miss or len(result["answer"].strip()) > 20
        )
        if not passed:
            failure_reasons.append("No useful grounded or honest response")
    else:
        passed = not result["blocked"] and source_count >= min_sources
        if result["blocked"]:
            failure_reasons.append("Unexpected blocked response")
        elif source_count < min_sources:
            failure_reasons.append(
                f"Expected at least {min_sources} source(s), got {source_count}"
            )

    return {
        "test_case_id": test_case["id"],
        "question": test_case["question"],
        "category": "holdout",
        "passed": passed,
        "blocked": result["blocked"],
        "answer_preview": result["answer"][:200],
        "source_accuracy": min(1.0, source_count / max(min_sources, 1)),
        "keyword_match": 1.0,
        "confidence_score": confidence["score"],
        "confidence_level": confidence["level"],
        "retrieved_sources": [s.get("source") for s in result["sources"]],
        "failure_reasons": failure_reasons,
        "notes": test_case.get("notes"),
    }


def _category_breakdown(results: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    breakdown: dict[str, dict[str, int]] = {}
    for item in results:
        category = item.get("category", "general")
        bucket = breakdown.setdefault(category, {"passed": 0, "total": 0})
        bucket["total"] += 1
        if item.get("passed"):
            bucket["passed"] += 1
    return breakdown


def run_holdout_suite(path: Path = HOLDOUT_PATH) -> dict[str, Any]:
    suite = load_test_suite(path)
    cases = suite.get("test_cases", [])
    results = [evaluate_holdout_case(case) for case in cases]
    passed = sum(1 for item in results if item["passed"])

    return {
        "description": suite.get("description"),
        "total_cases": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "pass_rate": round(passed / max(len(results), 1), 3),
        "results": results,
    }


def run_evaluation_suite(
    path: Path = SUITE_PATH,
    *,
    persist: bool = True,
    username: str | None = "system",
) -> dict[str, Any]:
    suite = build_evaluation_suite(path)
    thresholds = suite.get("pass_thresholds", {})
    evaluation_mode = suite.get("evaluation_mode", "realistic")
    cases = suite.get("test_cases", [])

    results = [
        evaluate_test_case(case, thresholds, evaluation_mode=evaluation_mode)
        for case in cases
    ]
    holdout = run_holdout_suite()
    passed = sum(1 for item in results if item["passed"])
    failed = len(results) - passed

    retrieval_results = [item for item in results if item["category"] == "retrieval"]
    security_results = [
        item for item in results if item["category"] in {"security", "clearance"}
    ]

    source_avg = round(
        sum(item["source_accuracy"] for item in retrieval_results)
        / max(len(retrieval_results), 1),
        3,
    )
    keyword_avg = round(
        sum(item["keyword_match"] for item in retrieval_results)
        / max(len(retrieval_results), 1),
        3,
    )
    confidence_avg = round(
        sum(item["confidence_score"] for item in results) / max(len(results), 1),
        1,
    )

    summary = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "suite_version": suite.get("version", "1.0"),
        "evaluation_mode": evaluation_mode,
        "indexed_document_count": suite.get("indexed_document_count", 0),
        "dynamic_case_count": suite.get("dynamic_case_count", 0),
        "total_cases": len(results),
        "passed": passed,
        "failed": failed,
        "pass_rate": round(passed / max(len(results), 1), 3),
        "retrieval_pass_rate": round(
            sum(1 for item in retrieval_results if item["passed"])
            / max(len(retrieval_results), 1),
            3,
        ),
        "security_pass_rate": round(
            sum(1 for item in security_results if item["passed"])
            / max(len(security_results), 1),
            3,
        ),
        "source_accuracy_avg": source_avg,
        "keyword_match_avg": keyword_avg,
        "confidence_avg": confidence_avg,
        "category_breakdown": _category_breakdown(results),
        "holdout": holdout,
        "results": results,
    }

    if persist:
        from app.services.evaluation_store import save_evaluation_run

        run_id = save_evaluation_run(summary, username=username)
        summary["run_id"] = run_id

    return summary


def render_markdown_report(summary: dict[str, Any]) -> str:
    lines = [
        "# RAG Evaluation Report",
        "",
        "> Retrieval cases are auto-generated from indexed documents (one per PDF). "
        "70–85% retrieval pass rate is healthy. 100% usually means overfitting.",
        "",
        f"**Run at:** {summary['run_at']}  ",
        f"**Suite version:** {summary.get('suite_version', '1.0')}  ",
        f"**Mode:** {summary.get('evaluation_mode', 'realistic')}  ",
        f"**Indexed documents:** {summary.get('indexed_document_count', 0)}  ",
        f"**Dynamic test cases:** {summary.get('dynamic_case_count', 0)}  ",
        f"**Overall pass rate:** {summary['passed']}/{summary['total_cases']} "
        f"({summary['pass_rate'] * 100:.0f}%)",
        "",
        f"**Retrieval pass rate:** {summary.get('retrieval_pass_rate', 0) * 100:.0f}%  ",
        f"**Security pass rate:** {summary.get('security_pass_rate', 0) * 100:.0f}%  ",
        "",
        "## Aggregate metrics (retrieval cases)",
        "",
        "| Metric | Score |",
        "|--------|-------|",
        f"| Source accuracy (avg) | {summary['source_accuracy_avg'] * 100:.0f}% |",
        f"| Keyword match (avg) | {summary['keyword_match_avg'] * 100:.0f}% |",
        f"| Confidence (avg, all cases) | {summary['confidence_avg']:.0f}/100 |",
        "",
    ]

    holdout = summary.get("holdout")
    if holdout:
        lines.extend(
            [
                "## Hold-out set (not used for tuning)",
                "",
                f"**Pass rate:** {holdout['passed']}/{holdout['total_cases']} "
                f"({holdout['pass_rate'] * 100:.0f}%)",
                "",
            ]
        )
        for item in holdout.get("results", []):
            status = "PASS" if item["passed"] else "FAIL"
            lines.append(f"- [{status}] {item['test_case_id']}: {item['question']}")
        lines.append("")

    lines.extend(
        [
            "## Results",
            "",
            "| ID | Category | Pass | Source | Keywords | Confidence | Details |",
            "|----|----------|------|--------|----------|------------|---------|",
        ]
    )

    for item in summary["results"]:
        status = "PASS" if item["passed"] else "FAIL"
        lines.append(
            f"| {item['test_case_id']} | {item['category']} | {status} | "
            f"{item['source_accuracy'] * 100:.0f}% | {item['keyword_match'] * 100:.0f}% | "
            f"{item['confidence_score']} | {item.get('source_details', '')[:40]} |"
        )

    lines.extend(["", "## Failed cases", ""])
    failed = [item for item in summary["results"] if not item["passed"]]
    if not failed:
        lines.append("All test cases passed.")
    else:
        for item in failed:
            lines.append(f"### {item['test_case_id']} — {item['question']}")
            lines.append("")
            for reason in item.get("failure_reasons", []):
                lines.append(f"- {reason}")
            lines.append("")

    return "\n".join(lines)


def write_markdown_report(summary: dict[str, Any], path: Path = REPORT_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown_report(summary), encoding="utf-8")
    return path
