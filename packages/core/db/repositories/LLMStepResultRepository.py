from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.repositories.BaseRepository import BaseRepository


class LLMStepResultRepository(BaseRepository[LLMStepResult]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> LLMStepResult | None:
        stmt: Select[tuple[LLMStepResult]] = select(LLMStepResult).where(
            LLMStepResult.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_step_run_id(
        session: Session,
        step_run_id: UUID,
    ) -> LLMStepResult | None:
        session.flush()

        stmt: Select[tuple[LLMStepResult]] = (
            select(LLMStepResult)
            .where(LLMStepResult.step_run_id == step_run_id)
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def create_or_update(
        session: Session,
        step_run_id: UUID,
        payload: dict[str, object],
        score: float | None = None,
        summary: str | None = None,
        structured_output: dict[str, object] | None = None,
    ) -> LLMStepResult:
        existing_result = LLMStepResultRepository.find_by_step_run_id(
            session=session,
            step_run_id=step_run_id,
        )

        if existing_result is None:
            existing_result = LLMStepResult(
                id=uuid4(),
                step_run_id=step_run_id,
                payload=payload,
                score=score,
                summary=summary,
                structured_output=structured_output,
            )
            session.add(existing_result)
            return existing_result

        existing_result.payload = payload
        existing_result.score = score
        existing_result.summary = summary
        existing_result.structured_output = structured_output
        return existing_result
