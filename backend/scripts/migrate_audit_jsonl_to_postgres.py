"""Import JSONL audit log into PostgreSQL audit_events table."""

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import PROJECT_ROOT
from app.db.database import get_session, init_database
from app.db.models import AuditEventRecord

AUDIT_LOG_PATH = PROJECT_ROOT / "logs" / "security_audit.log"


def parse_timestamp(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return datetime.utcnow()


def main() -> None:
    if not AUDIT_LOG_PATH.exists():
        print(f"No log file at {AUDIT_LOG_PATH}")
        return

    init_database()
    imported = 0
    skipped = 0

    with get_session() as session:
        with AUDIT_LOG_PATH.open("r", encoding="utf-8") as log_file:
            for line in log_file:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    skipped += 1
                    continue

                session.add(
                    AuditEventRecord(
                        timestamp=parse_timestamp(entry.get("timestamp", "")),
                        event_type=entry.get("event_type", "unknown"),
                        message_preview=entry.get("message_preview", "")[:120],
                        risk_level=entry.get("risk_level", "low"),
                        blocked=bool(entry.get("blocked")),
                        reason=entry.get("reason", ""),
                        category=entry.get("category", "unknown"),
                        username=entry.get("username"),
                    )
                )
                imported += 1

        session.commit()

    print(f"Imported {imported} audit events ({skipped} skipped).")


if __name__ == "__main__":
    main()
