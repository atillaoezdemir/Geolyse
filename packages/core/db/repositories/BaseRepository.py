from abc import abstractmethod, ABC
from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy.orm import Session

from packages.core.db.models.Base import BaseModel

T = TypeVar("T", bound=BaseModel)


class BaseRepository(Generic[T], ABC):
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

    @staticmethod
    @abstractmethod
    def find_by_id(session: Session, entity_id: UUID) -> T | None:

        pass


