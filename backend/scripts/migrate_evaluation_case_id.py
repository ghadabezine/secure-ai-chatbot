"""Widen evaluation_results.test_case_id for dynamic document case ids."""

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import text

from app.db.database import engine


def main() -> int:
    with engine.begin() as conn:
        conn.execute(
            text(
                "ALTER TABLE evaluation_results "
                "ALTER COLUMN test_case_id TYPE VARCHAR(64)"
            )
        )
    print("Updated evaluation_results.test_case_id to VARCHAR(64)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
