import json
from collections import Counter
from pathlib import Path
from typing import Any

from app.services.audit_service import AUDIT_LOG_PATH


def build_audit_summary(log_path: Path = AUDIT_LOG_PATH, recent_limit: int = 20) -> dict[str, Any]:
    total_questions = 0
    blocked_requests = 0
    risk_breakdown: Counter = Counter()
    category_breakdown: Counter = Counter()
    all_events: list[dict[str, Any]] = []

    if not log_path.exists():
        return {
            "total_questions": 0,
            "blocked_requests": 0,
            "risk_breakdown": {},
            "category_breakdown": {},
            "recent_events": [],
        }

    with log_path.open("r", encoding="utf-8") as log_file:
        for line in log_file:
            line = line.strip()
            if not line:
                continue

            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue

            all_events.append(entry)

            if entry.get("event_type") == "chat.request":
                total_questions += 1

            if entry.get("blocked"):
                blocked_requests += 1

            risk_level = entry.get("risk_level")
            if risk_level:
                risk_breakdown[risk_level] += 1

            category = entry.get("category")
            if category:
                category_breakdown[category] += 1

    recent_events = list(reversed(all_events[-recent_limit:]))

    return {
        "total_questions": total_questions,
        "blocked_requests": blocked_requests,
        "risk_breakdown": dict(risk_breakdown),
        "category_breakdown": dict(category_breakdown),
        "recent_events": recent_events,
    }