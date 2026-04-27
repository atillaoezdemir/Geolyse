from typing import Generic, TypeVar, List, Type
from uuid import UUID

from sqlalchemy import select, Select
from sqlalchemy.orm import Session
from packages.core.db.models.Base import BaseModel

T = TypeVar("T", bound=BaseModel)


class BaseRepository(Generic[T]):
    """
    GENERIC BASE REPOSITORY IMPLEMENTING COMMON CRUD OPERATIONS.

    This class provides a reusable data access abstraction for all ORM models.
    It encapsulates SQLAlchemy session interactions and exposes a minimal,
    consistent API for persistence operations.

    Design decisions:
    - Uses SQLAlchemy 2.0 style (select + scalars)
    - Does NOT commit (transaction boundary is managed outside)
    - Works with any model inheriting from BaseModel
    - Keeps logic minimal to avoid over-abstraction (important for maintainability)

    Intended usage:
    - Extend this class for specific repositories (e.g., ProjectRepository)
    - Add domain-specific queries in child classes
    """
    def __init__(self, model: Type[T]):
        self.model = model

    def find_by_id(self, session: Session, entity_id: UUID) -> T | None:
        stmt: Select[tuple[T]] = select(self.model).where(self.model.id == entity_id)
        return session.scalar(stmt)

    def find_all(self, session: Session) -> List[T]:
        stmt: Select[tuple[T]] = select(self.model)
        return list(session.scalars(stmt).all())

