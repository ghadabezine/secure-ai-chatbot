from typing import Any

from sqlalchemy import func
from sqlmodel import select

from app.db.database import get_session
from app.db.models import AuditEventRecord


def _format_timestamp(value) -> str:
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def build_audit_summary(recent_limit: int = 20) -> dict[str, Any]:
    with get_session() as session:
        total_questions = session.exec(
            select(func.count())
            .select_from(AuditEventRecord)
            .where(AuditEventRecord.event_type == "chat.request")
        ).one()

        blocked_requests = session.exec(
            select(func.count())
            .select_from(AuditEventRecord)
            .where(AuditEventRecord.blocked == True)  # noqa: E712
        ).one()

        risk_rows = session.exec(
            select(AuditEventRecord.risk_level, func.count())
            .group_by(AuditEventRecord.risk_level)
        ).all()
        risk_breakdown = {level: count for level, count in risk_rows if level}

        category_rows = session.exec(
            select(AuditEventRecord.category, func.count())
            .group_by(AuditEventRecord.category)
        ).all()
        category_breakdown = {category: count for category, count in category_rows if category}

        recent = session.exec(
            select(AuditEventRecord)
            .order_by(AuditEventRecord.timestamp.desc())
            .limit(recent_limit)
        ).all()

        recent_events = [
            {
                "timestamp": _format_timestamp(event.timestamp),
                "event_type": event.event_type,
                "message_preview": event.message_preview,
                "risk_level": event.risk_level,
                "blocked": event.blocked,
                "reason": event.reason,
                "category": event.category,
                "username": event.username,
            }
            for event in recent
        ]

    return {
        "total_questions": total_questions,
        "blocked_requests": blocked_requests,
        "risk_breakdown": risk_breakdown,
        "category_breakdown": category_breakdown,
        "recent_events": recent_events,
    }
