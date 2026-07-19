from __future__ import annotations

from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.LLMCustomerInput import LLMCustomerInput
from packages.core.db.repositories.BaseRepository import BaseRepository


class LLMCustomerInputRepository(BaseRepository[LLMCustomerInput]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> LLMCustomerInput | None:
        stmt: Select[tuple[LLMCustomerInput]] = select(LLMCustomerInput).where(
            LLMCustomerInput.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_project(
        session: Session,
        project_id: UUID,
    ) -> list[LLMCustomerInput]:
        stmt: Select[tuple[LLMCustomerInput]] = (
            select(LLMCustomerInput)
            .where(LLMCustomerInput.project_id == project_id)
            .order_by(LLMCustomerInput.key.asc())
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_map_by_project(
        session: Session,
        project_id: UUID,
    ) -> dict[str, Any]:
        return {
            item.key: item.value
            for item in LLMCustomerInputRepository.find_by_project(session, project_id)
        }

    @staticmethod
    def upsert_many(
        session: Session,
        project_id: UUID,
        values: dict[str, Any],
    ) -> list[LLMCustomerInput]:
        session.flush()

        existing_by_key = {
            item.key: item
            for item in LLMCustomerInputRepository.find_by_project(
                session=session,
                project_id=project_id,
            )
        }

        updated_items: list[LLMCustomerInput] = []

        for key, value in sorted(values.items()):
            existing_item = existing_by_key.get(key)

            if existing_item is None:
                existing_item = LLMCustomerInput(
                    id=uuid4(),
                    project_id=project_id,
                    key=key,
                    value=value,
                )
                session.add(existing_item)
            else:
                existing_item.value = value

            updated_items.append(existing_item)

        session.flush()

        return updated_items
