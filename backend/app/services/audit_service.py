import json
from datetime import datetime
from pathlib import Path

from app.config import PROJECT_ROOT

AUDIT_LOG_PATH = PROJECT_ROOT / "logs" / "security_audit.log"


def _ensure_log_file() -> None:
    AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not AUDIT_LOG_PATH.exists():
        AUDIT_LOG_PATH.touch()


def log_security_event(
    event_type: str,
    message: str,
    risk_level: str,
    blocked: bool,
    reason: str,
    category: str,
) -> None:
    _ensure_log_file()

    entry = {
        "timestamp": datetime.now().isoformat(),
        "event_type": event_type,
        "message_preview": message[:120],
        "risk_level": risk_level,
        "blocked": blocked,
        "reason": reason,
        "category": category,
    }

    with AUDIT_LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(entry) + "\n")
