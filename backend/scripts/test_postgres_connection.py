"""Test PostgreSQL connection and list tables."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.database import DATABASE_URL, check_database_connection, init_database


def main() -> None:
    print(f"DATABASE_URL: {DATABASE_URL.split('@')[-1] if '@' in DATABASE_URL else DATABASE_URL}")
    result = check_database_connection()
    print(f"Connection: {result}")

    if result.get("status") != "connected":
        sys.exit(1)

    init_database()
    print("Tables created/verified successfully.")


if __name__ == "__main__":
    main()
