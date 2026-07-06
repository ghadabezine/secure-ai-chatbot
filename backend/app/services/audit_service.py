from datetime import datetime, timezone

from app.db.database import get_session
from app.db.models import AuditEventRecord


def log_security_event(
    event_type: str,
    message: str,
    risk_level: str,
    blocked: bool,
    reason: str,
    category: str,
    username: str | None = None,
) -> None:
    entry = AuditEventRecord(
        timestamp=datetime.now(timezone.utc),
        event_type=event_type,
        message_preview=message[:120],
        risk_level=risk_level,
        blocked=blocked,
        reason=reason,
        category=category,
        username=username,
    )

    with get_session() as session:
        session.add(entry)
        session.commit()
