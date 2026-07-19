from __future__ import annotations

from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.LLMDerivedVariable import LLMDerivedVariable
from packages.core.db.repositories.BaseRepository import BaseRepository


class LLMDerivedVariableRepository(BaseRepository[LLMDerivedVariable]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> LLMDerivedVariable | None:
        stmt: Select[tuple[LLMDerivedVariable]] = select(LLMDerivedVariable).where(
            LLMDerivedVariable.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_project(
        session: Session,
        project_id: UUID,
    ) -> list[LLMDerivedVariable]:
        stmt: Select[tuple[LLMDerivedVariable]] = (
            select(LLMDerivedVariable)
            .where(LLMDerivedVariable.project_id == project_id)
            .order_by(LLMDerivedVariable.key.asc())
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_map_by_project(
        session: Session,
        project_id: UUID,
    ) -> dict[str, Any]:
        return {
            item.key: item.value
            for item in LLMDerivedVariableRepository.find_by_project(session, project_id)
        }

    @staticmethod
    def upsert_many(
        session: Session,
        project_id: UUID,
        values: dict[str, Any],
        source_step_run_id: UUID | None = None,
    ) -> list[LLMDerivedVariable]:
        session.flush()

        existing_by_key = {
            item.key: item
            for item in LLMDerivedVariableRepository.find_by_project(
                session=session,
                project_id=project_id,
            )
        }

        updated_items: list[LLMDerivedVariable] = []

        for key, value in sorted(values.items()):
            existing_item = existing_by_key.get(key)

            if existing_item is None:
                existing_item = LLMDerivedVariable(
                    id=uuid4(),
                    project_id=project_id,
                    key=key,
                    value=value,
                    source_step_run_id=source_step_run_id,
                )
                session.add(existing_item)
            else:
                existing_item.value = value
                existing_item.source_step_run_id = source_step_run_id

            updated_items.append(existing_item)

        session.flush()

        return updated_items
