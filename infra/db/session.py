from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Iterator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import packages.core.db.models  # noqa: F401

load_dotenv()


def _read_non_empty_env(name: str) -> str | None:
    value = os.getenv(name)

    if value is None or not value.strip():
        return None

    return value


def _read_database_url() -> str:
    database_url = _read_non_empty_env("DATABASE_URL")

    if database_url is None:
        raise RuntimeError(
            "DATABASE_URL must be set in the environment or .env before creating a DB session."
        )

    return database_url


DATABASE_URL = _read_database_url()

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


@contextmanager
def get_session() -> Iterator[Session]:
    session: Session = SessionLocal()

    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
