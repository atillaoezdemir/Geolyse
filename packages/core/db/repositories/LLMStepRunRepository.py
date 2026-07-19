from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun, LLMStepRunMode, LLMStepRunStatus
from packages.core.db.repositories.BaseRepository import BaseRepository


class LLMStepRunRepository(BaseRepository[LLMStepRun]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> LLMStepRun | None:
        stmt: Select[tuple[LLMStepRun]] = select(LLMStepRun).where(
            LLMStepRun.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def create(
        session: Session,
        project_id: UUID,
        criterion_id: UUID,
        resolved_context: dict[str, object],
        provider: str,
        mode: LLMStepRunMode = LLMStepRunMode.AGGREGATE,
        parent_step_run_id: UUID | None = None,
        page_url: str | None = None,
    ) -> LLMStepRun:
        step_run = LLMStepRun(
            id=uuid4(),
            project_id=project_id,
            criterion_id=criterion_id,
            status=LLMStepRunStatus.PENDING,
            provider=provider,
            mode=mode,
            parent_step_run_id=parent_step_run_id,
            page_url=page_url,
            resolved_context=resolved_context,
            started_at=_now(),
        )
        session.add(step_run)
        session.flush()
        return step_run

    @staticmethod
    def update_status(
        session: Session,
        step_run: LLMStepRun,
        status: LLMStepRunStatus,
        error_message: str | None = None,
        finished_at: datetime | None = None,
    ) -> None:
        step_run.status = status
        step_run.error_message = error_message
        step_run.finished_at = finished_at or _now()
        step_run.updated_at = _now()

    @staticmethod
    def find_history_by_project(
        session: Session,
        project_id: UUID,
    ) -> list[SimpleNamespace]:
        session.flush()

        stmt = (
            select(
                LLMStepRun.id.label("run_id"),
                LLMStepRun.status.label("status"),
                LLMStepRun.provider.label("provider"),
                LLMStepRun.mode.label("mode"),
                LLMStepRun.page_url.label("page_url"),
                LLMStepRun.error_message.label("error_message"),
                LLMStepRun.resolved_context.label("resolved_context"),
                LLMStepRun.started_at.label("started_at"),
                LLMStepRun.finished_at.label("finished_at"),
                LLMCriterion.code.label("criteria_code"),
                LLMCriterion.description.label("criteria_description"),
                LLMStepResult.score.label("result_score"),
                LLMStepResult.summary.label("result_summary"),
                LLMStepResult.structured_output.label("result_structured_output"),
                LLMStepResult.payload.label("result_payload"),
            )
            .join(LLMCriterion, LLMCriterion.id == LLMStepRun.criterion_id)
            .outerjoin(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
            .where(LLMStepRun.project_id == project_id)
            .where(LLMStepRun.parent_step_run_id.is_(None))
            .order_by(LLMStepRun.started_at.desc(), LLMStepRun.created_at.desc())
        )

        rows = session.execute(stmt).all()

        return [
            SimpleNamespace(
                run_id=row.run_id,
                status=row.status,
                provider=row.provider,
                mode=row.mode,
                page_url=row.page_url,
                error_message=row.error_message,
                resolved_context=row.resolved_context,
                started_at=row.started_at,
                finished_at=row.finished_at,
                criteria_code=row.criteria_code,
                criteria_description=row.criteria_description,
                result_score=row.result_score,
                result_summary=row.result_summary,
                result_structured_output=row.result_structured_output,
                result_payload=row.result_payload,
            )
            for row in rows
        ]

    @staticmethod
    def find_children_by_parent_ids(
        session: Session,
        parent_run_ids: list[UUID],
    ) -> list[SimpleNamespace]:
        if not parent_run_ids:
            return []

        stmt = (
            select(
                LLMStepRun.id.label("run_id"),
                LLMStepRun.parent_step_run_id.label("parent_step_run_id"),
                LLMStepRun.status.label("status"),
                LLMStepRun.provider.label("provider"),
                LLMStepRun.mode.label("mode"),
                LLMStepRun.page_url.label("page_url"),
                LLMStepRun.error_message.label("error_message"),
                LLMStepRun.resolved_context.label("resolved_context"),
                LLMStepRun.started_at.label("started_at"),
                LLMStepRun.finished_at.label("finished_at"),
                LLMCriterion.code.label("criteria_code"),
                LLMCriterion.description.label("criteria_description"),
                LLMStepResult.score.label("result_score"),
                LLMStepResult.summary.label("result_summary"),
                LLMStepResult.structured_output.label("result_structured_output"),
                LLMStepResult.payload.label("result_payload"),
            )
            .join(LLMCriterion, LLMCriterion.id == LLMStepRun.criterion_id)
            .outerjoin(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
            .where(LLMStepRun.parent_step_run_id.in_(parent_run_ids))
            .order_by(LLMStepRun.started_at.asc(), LLMStepRun.created_at.asc())
        )

        rows = session.execute(stmt).all()

        return [
            SimpleNamespace(
                run_id=row.run_id,
                parent_step_run_id=row.parent_step_run_id,
                status=row.status,
                provider=row.provider,
                mode=row.mode,
                page_url=row.page_url,
                error_message=row.error_message,
                resolved_context=row.resolved_context,
                started_at=row.started_at,
                finished_at=row.finished_at,
                criteria_code=row.criteria_code,
                criteria_description=row.criteria_description,
                result_score=row.result_score,
                result_summary=row.result_summary,
                result_structured_output=row.result_structured_output,
                result_payload=row.result_payload,
            )
            for row in rows
        ]


def _now() -> datetime:
    return datetime.now(timezone.utc)
