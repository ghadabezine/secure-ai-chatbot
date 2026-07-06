import os
from contextlib import contextmanager

from dotenv import load_dotenv
from sqlmodel import Session, SQLModel, create_engine, text

from app.config import ENV_FILE

load_dotenv(ENV_FILE)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@127.0.0.1:5432/secure_chatbot",
)

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 5},
)


def init_database() -> None:
    from app.db import models  # noqa: F401

    SQLModel.metadata.create_all(engine)


@contextmanager
def get_session():
    with Session(engine) as session:
        yield session


def check_database_connection() -> dict:
    try:
        with Session(engine) as session:
            session.exec(text("SELECT 1"))
        return {"status": "connected", "url": _safe_database_url()}
    except Exception as error:
        return {"status": "error", "detail": str(error)}


def _safe_database_url() -> str:
    if "@" not in DATABASE_URL:
        return DATABASE_URL
    prefix, _, host_part = DATABASE_URL.partition("@")
    scheme = prefix.split("://")[0] if "://" in prefix else "postgresql"
    return f"{scheme}://***@{host_part}"
