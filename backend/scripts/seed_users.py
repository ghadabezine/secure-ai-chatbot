"""
Seed default users into PostgreSQL.

Usage:
    python backend/scripts/seed_users.py
"""

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.db.database import init_database
from app.db.models import User
from app.db.database import get_session
from app.services.user_service import seed_default_users
from sqlmodel import select


def main() -> None:
    init_database()
    with get_session() as session:
        count = len(session.exec(select(User)).all())

    if count > 0:
        print(f"PostgreSQL already has {count} user(s). Skipping seed.")
        return

    seed_default_users()
    print("Seeded default users in PostgreSQL: employee, manager, admin")


if __name__ == "__main__":
    main()
