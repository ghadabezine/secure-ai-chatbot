"""
Add a user to PostgreSQL.

Usage:
    python backend/scripts/add_user.py --username ghada --password mypass123 --role employee --clearance internal

    python backend/scripts/add_user.py --username hr_lead --password hr123 --role manager --clearance confidential --sensitive

List users:
    python backend/scripts/add_user.py --list
"""

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.user_service import create_user, list_users


def main() -> int:
    parser = argparse.ArgumentParser(description="Add or list chatbot users in PostgreSQL")
    parser.add_argument("--list", action="store_true", help="List all active users")
    parser.add_argument("--username", help="Login username")
    parser.add_argument("--password", help="Login password")
    parser.add_argument(
        "--role",
        default="employee",
        choices=["employee", "manager", "admin"],
        help="Role (default: employee)",
    )
    parser.add_argument(
        "--clearance",
        default="internal",
        choices=["public", "internal", "confidential", "restricted"],
        help="Document clearance level (default: internal)",
    )
    parser.add_argument(
        "--sensitive",
        action="store_true",
        help="Allow sensitive questions (salary, SSN, etc.)",
    )
    args = parser.parse_args()

    if args.list:
        users = list_users()
        if not users:
            print("No users found.")
            return 0
        print(f"{'Username':<20} {'Role':<10} {'Clearance':<14} {'Sensitive':<10}")
        print("-" * 56)
        for user in users:
            print(
                f"{user['username']:<20} {user['role']:<10} "
                f"{user['clearance_level']:<14} {str(user['can_ask_sensitive']):<10}"
            )
        return 0

    if not args.username or not args.password:
        parser.error("--username and --password are required (or use --list)")

    try:
        user = create_user(
            username=args.username,
            password=args.password,
            role=args.role,
            clearance_level=args.clearance,
            can_ask_sensitive=args.sensitive,
        )
    except ValueError as error:
        print(f"ERROR: {error}")
        return 1
    except Exception as error:
        print(f"ERROR: {error}")
        print("Check PostgreSQL connection: python backend/scripts/test_postgres_connection.py")
        return 1

    print(f"Created user '{user['username']}'")
    print(f"  role: {user['role']}")
    print(f"  clearance: {user['clearance_level']}")
    print(f"  can_ask_sensitive: {user['can_ask_sensitive']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
