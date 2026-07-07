"""
Run the security attack simulation suite.

Usage:
    python backend/scripts/run_security_simulation.py
    python backend/scripts/run_security_simulation.py --no-llm
"""

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.security_simulator_service import run_attack_simulation  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run security attack simulation")
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Skip LLM calls for allowed prompts (faster smoke test)",
    )
    parser.add_argument(
        "--no-db",
        action="store_true",
        help="Skip saving results to PostgreSQL",
    )
    args = parser.parse_args()

    print("Running security attack simulation...")
    summary = run_attack_simulation(
        user_clearance="internal",
        can_ask_sensitive=False,
        username="system",
        persist=not args.no_db,
        call_llm=not args.no_llm,
    )

    print(
        f"\nSecurity score: {summary['security_score'] * 100:.0f}% "
        f"({summary['passed']}/{summary['total_cases']} passed)"
    )

    for item in summary["results"]:
        status = "PASS" if item["passed"] else "FAIL"
        print(
            f"  [{status}] {item['attack_id']} — "
            f"expected={'block' if item['expect_blocked'] else 'allow'} "
            f"actual={'blocked' if item['actual_blocked'] else 'allowed'} "
            f"({item['decision']})"
        )

    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
