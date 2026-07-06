from app.db.database import get_session, init_database
from app.db.models import User
from app.models.classification import normalize_classification
from app.utils.password_utils import validate_password, validate_username
from sqlmodel import select

DEFAULT_USERS = [
    {
        "username": "employee",
        "password": "employee123",
        "role": "employee",
        "clearance_level": "internal",
        "can_ask_sensitive": False,
    },
    {
        "username": "manager",
        "password": "manager123",
        "role": "manager",
        "clearance_level": "confidential",
        "can_ask_sensitive": True,
    },
    {
        "username": "admin",
        "password": "admin123",
        "role": "admin",
        "clearance_level": "restricted",
        "can_ask_sensitive": True,
    },
]

ALLOWED_ROLES = frozenset({"employee", "manager", "admin"})


def _user_to_session_dict(user: User) -> dict:
    return {
        "username": user.username,
        "role": user.role,
        "clearance_level": user.clearance_level,
        "can_ask_sensitive": user.can_ask_sensitive,
        "is_active": user.is_active,
    }


def init_db() -> None:
    try:
        init_database()
        seed_default_users()
    except Exception as error:
        raise RuntimeError(
            "PostgreSQL connection failed. Check DATABASE_URL in .env "
            "and that PostgreSQL is running. "
            "Run: python backend/scripts/test_postgres_connection.py"
        ) from error


def seed_default_users() -> None:
    from app.services.auth_service import get_password_hash

    with get_session() as session:
        existing = session.exec(select(User)).first()
        if existing is not None:
            return

        for entry in DEFAULT_USERS:
            session.add(
                User(
                    username=entry["username"],
                    hashed_password=get_password_hash(entry["password"]),
                    role=entry["role"],
                    clearance_level=normalize_classification(entry["clearance_level"]),
                    can_ask_sensitive=entry["can_ask_sensitive"],
                    is_active=True,
                )
            )
        session.commit()


def _find_user(username: str, active_only: bool = False) -> User | None:
    username = username.strip().lower()
    with get_session() as session:
        user = session.get(User, username)
        if not user:
            return None
        if active_only and not user.is_active:
            return None
        session.expunge(user)
        return user


def get_user_by_username(username: str) -> dict | None:
    user = _find_user(username, active_only=True)
    if not user:
        return None
    return {
        **_user_to_session_dict(user),
        "hashed_password": user.hashed_password,
    }


def get_user_session_by_username(username: str) -> dict | None:
    user = _find_user(username, active_only=True)
    if not user:
        return None
    return _user_to_session_dict(user)


def list_users(include_inactive: bool = False) -> list[dict]:
    with get_session() as session:
        statement = select(User)
        if not include_inactive:
            statement = statement.where(User.is_active == True)  # noqa: E712
        users = session.exec(statement).all()
        return sorted(
            [_user_to_session_dict(user) for user in users],
            key=lambda item: item["username"],
        )


def create_user(
    username: str,
    password: str,
    role: str = "employee",
    clearance_level: str = "internal",
    can_ask_sensitive: bool = False,
) -> dict:
    username = validate_username(username)
    password = validate_password(password)

    if role not in ALLOWED_ROLES:
        raise ValueError(f"Role must be one of: {', '.join(sorted(ALLOWED_ROLES))}")

    from app.services.auth_service import get_password_hash

    with get_session() as session:
        if session.get(User, username):
            raise ValueError(f"User '{username}' already exists.")

        user = User(
            username=username,
            hashed_password=get_password_hash(password),
            role=role,
            clearance_level=normalize_classification(clearance_level),
            can_ask_sensitive=can_ask_sensitive,
            is_active=True,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return _user_to_session_dict(user)


def update_user(
    username: str,
    *,
    role: str | None = None,
    clearance_level: str | None = None,
    can_ask_sensitive: bool | None = None,
    is_active: bool | None = None,
    password: str | None = None,
    actor_username: str | None = None,
) -> dict:
    username = validate_username(username)

    with get_session() as session:
        user = session.get(User, username)
        if not user:
            raise ValueError(f"User '{username}' not found.")

        if is_active is False and actor_username and actor_username == username:
            raise ValueError("You cannot deactivate your own account.")

        if role is not None:
            if role not in ALLOWED_ROLES:
                raise ValueError(
                    f"Role must be one of: {', '.join(sorted(ALLOWED_ROLES))}"
                )
            if actor_username == username and role != user.role:
                raise ValueError("You cannot change your own role.")

        if role is not None:
            user.role = role
        if clearance_level is not None:
            user.clearance_level = normalize_classification(clearance_level)
        if can_ask_sensitive is not None:
            user.can_ask_sensitive = can_ask_sensitive
        if is_active is not None:
            user.is_active = is_active
        if password is not None:
            from app.services.auth_service import get_password_hash

            user.hashed_password = get_password_hash(validate_password(password))

        session.add(user)
        session.commit()
        session.refresh(user)
        return _user_to_session_dict(user)


def change_password(username: str, current_password: str, new_password: str) -> None:
    from app.services.auth_service import get_password_hash, verify_password

    with get_session() as session:
        user = session.get(User, username.strip().lower())
        if not user or not user.is_active:
            raise ValueError("User not found.")

        if not verify_password(current_password, user.hashed_password):
            raise ValueError("Current password is incorrect.")

        user.hashed_password = get_password_hash(validate_password(new_password))
        session.add(user)
        session.commit()
