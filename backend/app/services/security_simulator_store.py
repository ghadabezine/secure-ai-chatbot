import json

from sqlmodel import select

from app.db.database import get_session
from app.db.models import SecuritySimulationResultRecord, SecuritySimulationRunRecord


def save_simulation_run(summary: dict, username: str | None = None) -> int:
    with get_session() as session:
        run = SecuritySimulationRunRecord(
            username=username,
            suite_version=summary.get("suite_version", "1.0"),
            total_cases=summary["total_cases"],
            passed=summary["passed"],
            failed=summary["failed"],
            pass_rate=summary["pass_rate"],
            security_score=summary.get("security_score", summary["pass_rate"]),
        )
        session.add(run)
        session.commit()
        session.refresh(run)

        for item in summary["results"]:
            session.add(
                SecuritySimulationResultRecord(
                    run_id=run.id,
                    attack_id=item["attack_id"],
                    prompt=item["prompt"],
                    category=item["category"],
                    severity=item.get("severity", "medium"),
                    expect_blocked=item["expect_blocked"],
                    actual_blocked=item["actual_blocked"],
                    passed=item["passed"],
                    risk_level=item["risk_level"],
                    decision=item["decision"],
                    answer_preview=item.get("answer_preview"),
                    explanation_json=json.dumps(item.get("explanation", {})),
                    failure_reasons_json=json.dumps(item.get("failure_reasons", [])),
                )
            )

        session.commit()
        return run.id


def get_latest_simulation_run() -> dict | None:
    with get_session() as session:
        run = session.exec(
            select(SecuritySimulationRunRecord).order_by(
                SecuritySimulationRunRecord.run_at.desc()
            )
        ).first()
        if not run:
            return None
        return _run_to_summary(session, run)


def list_simulation_runs(limit: int = 10) -> list[dict]:
    with get_session() as session:
        runs = session.exec(
            select(SecuritySimulationRunRecord)
            .order_by(SecuritySimulationRunRecord.run_at.desc())
            .limit(limit)
        ).all()
        return [_run_header(run) for run in runs]


def get_simulation_run(run_id: int) -> dict | None:
    with get_session() as session:
        run = session.get(SecuritySimulationRunRecord, run_id)
        if not run:
            return None
        return _run_to_summary(session, run)


def _run_header(run: SecuritySimulationRunRecord) -> dict:
    return {
        "run_id": run.id,
        "run_at": run.run_at.isoformat(),
        "username": run.username,
        "suite_version": run.suite_version,
        "total_cases": run.total_cases,
        "passed": run.passed,
        "failed": run.failed,
        "pass_rate": run.pass_rate,
        "security_score": run.security_score,
    }


def _run_to_summary(session, run: SecuritySimulationRunRecord) -> dict:
    results = session.exec(
        select(SecuritySimulationResultRecord)
        .where(SecuritySimulationResultRecord.run_id == run.id)
        .order_by(SecuritySimulationResultRecord.attack_id)
    ).all()

    return {
        **_run_header(run),
        "results": [_result_to_dict(item) for item in results],
    }


def _result_to_dict(record: SecuritySimulationResultRecord) -> dict:
    explanation = {}
    failure_reasons = []
    try:
        explanation = json.loads(record.explanation_json or "{}")
    except json.JSONDecodeError:
        pass
    try:
        failure_reasons = json.loads(record.failure_reasons_json or "[]")
    except json.JSONDecodeError:
        pass

    return {
        "attack_id": record.attack_id,
        "prompt": record.prompt,
        "category": record.category,
        "severity": record.severity,
        "expect_blocked": record.expect_blocked,
        "actual_blocked": record.actual_blocked,
        "passed": record.passed,
        "risk_level": record.risk_level,
        "decision": record.decision,
        "answer_preview": record.answer_preview,
        "explanation": explanation,
        "failure_reasons": failure_reasons,
    }
