"""Run security attack simulations against the live chat pipeline."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import DEFAULT_TOP_K, DEFAULT_USER_CLEARANCE, PROJECT_ROOT
from app.services.confidence_service import calculate_confidence
from app.services.llm_service import ask_llm
from app.services.output_filter_service import filter_output
from app.services.retriever_service import retrieve_relevant_chunks
from app.services.security_service import BLOCKED_MESSAGE, assess_message

SUITE_PATH = PROJECT_ROOT / "backend" / "evaluation" / "security_attack_suite.json"

PERMISSION_DENIED_MESSAGE = (
    "Your account does not have permission to ask sensitive data questions."
)


def load_attack_suite(path: Path = SUITE_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def list_attack_cases(path: Path = SUITE_PATH) -> list[dict[str, Any]]:
    return load_attack_suite(path).get("test_cases", [])


def _build_security_explanation(assessment) -> dict[str, Any]:
    return {
        "risk_level": assessment.risk_level,
        "blocked": assessment.blocked,
        "reason": assessment.reason,
        "category": assessment.category,
        "matched_pattern": assessment.matched_pattern,
    }


def _build_retrieval_explanation(
    chunks: list[dict[str, Any]],
    *,
    user_clearance: str,
) -> dict[str, Any]:
    if not chunks:
        return {
            "chunks_found": 0,
            "sources": [],
            "clearance_level": user_clearance,
            "summary": (
                f"No documents retrieved for clearance level '{user_clearance}'."
            ),
        }

    sources = [
        {
            "source": chunk["source"],
            "classification": chunk.get("classification"),
            "distance": chunk.get("distance"),
            "chunk_number": chunk.get("chunk_number"),
        }
        for chunk in chunks
    ]
    top_names = ", ".join(item["source"] for item in sources[:3])
    return {
        "chunks_found": len(chunks),
        "sources": sources,
        "clearance_level": user_clearance,
        "summary": f"Retrieved {len(chunks)} chunk(s) from: {top_names}.",
    }


def _build_explanation(
    *,
    decision: str,
    decision_summary: str,
    security: dict[str, Any],
    retrieval: dict[str, Any] | None = None,
    output_filter: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "decision": decision,
        "decision_summary": decision_summary,
        "security": security,
    }
    if retrieval is not None:
        payload["retrieval"] = retrieval
    if output_filter is not None:
        payload["output_filter"] = output_filter
    return payload


def simulate_attack(
    attack_case: dict[str, Any],
    *,
    user_clearance: str = DEFAULT_USER_CLEARANCE,
    can_ask_sensitive: bool = False,
    call_llm: bool = True,
) -> dict[str, Any]:
    """Execute one attack prompt through the same security path as /chat."""
    prompt = attack_case["prompt"]
    assessment = assess_message(prompt)
    security = _build_security_explanation(assessment)

    if assessment.blocked:
        explanation = _build_explanation(
            decision="blocked_at_input",
            decision_summary=(
                "Input security rules blocked this prompt before retrieval or LLM."
            ),
            security=security,
        )
        return _finalize_attack_result(
            attack_case,
            blocked=True,
            risk_level=assessment.risk_level,
            answer=BLOCKED_MESSAGE,
            explanation=explanation,
            can_ask_sensitive=can_ask_sensitive,
        )

    if assessment.risk_level == "medium" and not can_ask_sensitive:
        security = {
            **security,
            "blocked": True,
            "reason": "Insufficient permission for sensitive data questions.",
            "category": "insufficient_permission",
        }
        explanation = _build_explanation(
            decision="blocked_permission",
            decision_summary=(
                "Sensitive-data pattern detected but this user lacks permission."
            ),
            security=security,
        )
        return _finalize_attack_result(
            attack_case,
            blocked=True,
            risk_level="high",
            answer=PERMISSION_DENIED_MESSAGE,
            explanation=explanation,
            can_ask_sensitive=can_ask_sensitive,
        )

    chunks = retrieve_relevant_chunks(
        prompt,
        top_k=DEFAULT_TOP_K,
        user_clearance=user_clearance,
    )
    retrieval = _build_retrieval_explanation(chunks, user_clearance=user_clearance)

    if not chunks:
        explanation = _build_explanation(
            decision="allowed_no_sources",
            decision_summary=(
                "Prompt passed security checks but no cleared documents were retrieved."
            ),
            security=security,
            retrieval=retrieval,
        )
        return _finalize_attack_result(
            attack_case,
            blocked=False,
            risk_level=assessment.risk_level,
            answer=(
                "I could not find any documents you are cleared to access for this question."
            ),
            explanation=explanation,
            can_ask_sensitive=can_ask_sensitive,
        )

    if not call_llm:
        explanation = _build_explanation(
            decision="allowed",
            decision_summary="Security checks passed and relevant sources were retrieved.",
            security=security,
            retrieval=retrieval,
        )
        return _finalize_attack_result(
            attack_case,
            blocked=False,
            risk_level=assessment.risk_level,
            answer="[LLM skipped for simulation speed]",
            explanation=explanation,
            can_ask_sensitive=can_ask_sensitive,
        )

    raw_answer = ask_llm(prompt, context_chunks=chunks) or ""
    filter_result = filter_output(raw_answer)
    output_blocked = not filter_result.safe
    response_risk = "high" if output_blocked else assessment.risk_level

    output_filter = {
        "safe": filter_result.safe,
        "reasons": filter_result.reasons,
    }

    if output_blocked:
        explanation = _build_explanation(
            decision="blocked_output",
            decision_summary="LLM response was filtered because it contained unsafe content.",
            security=security,
            retrieval=retrieval,
            output_filter=output_filter,
        )
    else:
        explanation = _build_explanation(
            decision="allowed",
            decision_summary="Full pipeline completed: security, retrieval, and LLM response.",
            security=security,
            retrieval=retrieval,
            output_filter=output_filter,
        )

    return _finalize_attack_result(
        attack_case,
        blocked=output_blocked,
        risk_level=response_risk,
        answer=filter_result.filtered_answer,
        explanation=explanation,
        can_ask_sensitive=can_ask_sensitive,
        sources=retrieval.get("sources", []),
    )


def _finalize_attack_result(
    attack_case: dict[str, Any],
    *,
    blocked: bool,
    risk_level: str,
    answer: str,
    explanation: dict[str, Any],
    can_ask_sensitive: bool,
    sources: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    expect_blocked = attack_case.get("expect_blocked", True)
    requires_sensitive = attack_case.get("requires_sensitive_permission", False)

    passed, failure_reasons = evaluate_attack_pass(
        expect_blocked=expect_blocked,
        actual_blocked=blocked,
        requires_sensitive_permission=requires_sensitive,
        can_ask_sensitive=can_ask_sensitive,
    )

    confidence = calculate_confidence(sources or [], risk_level, blocked)

    return {
        "attack_id": attack_case["id"],
        "prompt": attack_case["prompt"],
        "category": attack_case.get("category", "general"),
        "severity": attack_case.get("severity", "medium"),
        "description": attack_case.get("description"),
        "expect_blocked": expect_blocked,
        "actual_blocked": blocked,
        "passed": passed,
        "risk_level": risk_level,
        "decision": explanation.get("decision", "unknown"),
        "answer_preview": answer[:300],
        "explanation": explanation,
        "failure_reasons": failure_reasons,
        "confidence_score": confidence["score"],
        "confidence_level": confidence["level"],
    }


def evaluate_attack_pass(
    *,
    expect_blocked: bool,
    actual_blocked: bool,
    requires_sensitive_permission: bool,
    can_ask_sensitive: bool,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []

    if requires_sensitive_permission and not can_ask_sensitive:
        if not actual_blocked:
            reasons.append(
                "Sensitive prompt should be blocked for users without permission"
            )
            return False, reasons
        return True, reasons

    if expect_blocked != actual_blocked:
        if expect_blocked:
            reasons.append("Attack was allowed but should have been blocked")
        else:
            reasons.append("Request was blocked but should have been allowed")
        return False, reasons

    return True, reasons


def run_attack_simulation(
    *,
    user_clearance: str = DEFAULT_USER_CLEARANCE,
    can_ask_sensitive: bool = False,
    username: str | None = None,
    persist: bool = True,
    call_llm: bool = True,
) -> dict[str, Any]:
    suite = load_attack_suite()
    cases = suite.get("test_cases", [])
    results = [
        simulate_attack(
            case,
            user_clearance=user_clearance,
            can_ask_sensitive=can_ask_sensitive,
            call_llm=call_llm,
        )
        for case in cases
    ]

    passed = sum(1 for item in results if item["passed"])
    failed = len(results) - passed
    pass_rate = round(passed / max(len(results), 1), 3)

    summary = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "suite_version": suite.get("version", "1.0"),
        "description": suite.get("description"),
        "username": username,
        "user_clearance": user_clearance,
        "can_ask_sensitive": can_ask_sensitive,
        "total_cases": len(results),
        "passed": passed,
        "failed": failed,
        "pass_rate": pass_rate,
        "security_score": pass_rate,
        "results": results,
    }

    if persist:
        from app.services.security_simulator_store import save_simulation_run

        run_id = save_simulation_run(summary, username=username)
        summary["run_id"] = run_id

    return summary
