from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.repositories.BaseRepository import BaseRepository


class LLMCriterionRepository(BaseRepository[LLMCriterion]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> LLMCriterion | None:
        stmt: Select[tuple[LLMCriterion]] = select(LLMCriterion).where(
            LLMCriterion.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_code(
        session: Session,
        code: str,
    ) -> LLMCriterion | None:
        stmt: Select[tuple[LLMCriterion]] = (
            select(LLMCriterion)
            .where(LLMCriterion.code == code)
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_active(session: Session) -> list[LLMCriterion]:
        stmt: Select[tuple[LLMCriterion]] = (
            select(LLMCriterion)
            .where(LLMCriterion.is_active.is_(True))
            .order_by(LLMCriterion.code.asc())
        )
        return list(session.scalars(stmt).all())
