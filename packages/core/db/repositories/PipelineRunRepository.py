from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.repositories.BaseRepository import BaseRepository
from packages.core.pipeline_runs import (
    PipelineRunStatus,
    sanitize_pipeline_error_message,
    sanitize_pipeline_error_type,
    validate_pipeline_run_transition,
)


class PipelineRunRepository(BaseRepository[PipelineRun]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> PipelineRun | None:
        stmt: Select[tuple[PipelineRun]] = select(PipelineRun).where(
            PipelineRun.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def create_queued(
        session: Session,
        pipeline_name: str,
        project_id: UUID | None = None,
    ) -> PipelineRun:
        pipeline_run = PipelineRun(
            id=uuid4(),
            pipeline_name=pipeline_name,
            status=PipelineRunStatus.QUEUED,
            project_id=project_id,
        )
        session.add(pipeline_run)
        return pipeline_run

    @staticmethod
    def attach_prefect_flow_run_id(
        session: Session,
        pipeline_run: PipelineRun,
        prefect_flow_run_id: str,
    ) -> None:
        pipeline_run.prefect_flow_run_id = prefect_flow_run_id
        pipeline_run.updated_at = _now()

    @staticmethod
    def transition_status(
        session: Session,
        pipeline_run: PipelineRun,
        new_status: PipelineRunStatus,
        transitioned_at: datetime | None = None,
    ) -> None:
        _apply_status_transition(
            pipeline_run=pipeline_run,
            new_status=new_status,
            transitioned_at=transitioned_at,
        )

    @staticmethod
    def record_failure(
        session: Session,
        pipeline_run: PipelineRun,
        error_type: str | None,
        error_message: str | None,
        transitioned_at: datetime | None = None,
    ) -> None:
        if pipeline_run.status != PipelineRunStatus.FAILED:
            _apply_status_transition(
                pipeline_run=pipeline_run,
                new_status=PipelineRunStatus.FAILED,
                transitioned_at=transitioned_at,
            )

        pipeline_run.error_type = sanitize_pipeline_error_type(error_type)
        pipeline_run.error_message = sanitize_pipeline_error_message(error_message)
        pipeline_run.updated_at = transitioned_at or _now()


def _apply_status_transition(
    pipeline_run: PipelineRun,
    new_status: PipelineRunStatus,
    transitioned_at: datetime | None = None,
) -> None:
    previous_status = pipeline_run.status
    validate_pipeline_run_transition(
        current_status=previous_status,
        new_status=new_status,
    )

    timestamp = transitioned_at or _now()
    pipeline_run.status = new_status
    pipeline_run.updated_at = timestamp

    if new_status == PipelineRunStatus.RUNNING and pipeline_run.started_at is None:
        pipeline_run.started_at = timestamp

    if new_status in {
        PipelineRunStatus.SUCCEEDED,
        PipelineRunStatus.FAILED,
        PipelineRunStatus.CANCELLED,
    }:
        pipeline_run.completed_at = timestamp


def _now() -> datetime:
    return datetime.now(timezone.utc)
