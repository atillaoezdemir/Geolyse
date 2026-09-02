from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.PipelineRunStage import PipelineRunStage
from packages.core.db.repositories.BaseRepository import BaseRepository
from packages.core.pipeline_runs import (
    PipelineRunStatus,
    PipelineRunStageStatus,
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
        config_snapshot: dict[str, Any] | None = None,
    ) -> PipelineRun:
        pipeline_run = PipelineRun(
            id=uuid4(),
            pipeline_name=pipeline_name,
            status=PipelineRunStatus.QUEUED,
            project_id=project_id,
            config_snapshot=config_snapshot or {},
        )
        session.add(pipeline_run)
        return pipeline_run

    @staticmethod
    def find_stages(session: Session, pipeline_run_id: UUID) -> list[PipelineRunStage]:
        stmt = (
            select(PipelineRunStage)
            .where(PipelineRunStage.pipeline_run_id == pipeline_run_id)
            .order_by(PipelineRunStage.created_at)
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_project(
        session: Session,
        project_id: UUID,
        limit: int = 20,
    ) -> list[PipelineRun]:
        stmt = (
            select(PipelineRun)
            .where(PipelineRun.project_id == project_id)
            .order_by(PipelineRun.created_at.desc())
            .limit(max(1, min(limit, 100)))
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def start_stage(
        session: Session,
        pipeline_run: PipelineRun,
        stage_name: str,
        prefect_flow_run_id: str | None = None,
    ) -> PipelineRunStage:
        now = _now()
        stage = PipelineRunStage(
            pipeline_run_id=pipeline_run.id,
            stage_name=stage_name,
            status=PipelineRunStageStatus.RUNNING,
            prefect_flow_run_id=prefect_flow_run_id,
            started_at=now,
        )
        pipeline_run.current_stage = stage_name
        pipeline_run.updated_at = now
        session.add(stage)
        session.flush()
        return stage

    @staticmethod
    def complete_stage(
        session: Session,
        pipeline_run: PipelineRun,
        stage: PipelineRunStage,
        metrics: dict[str, Any] | None = None,
        error_count: int = 0,
    ) -> None:
        now = _now()
        stage.status = PipelineRunStageStatus.SUCCEEDED
        stage.completed_at = now
        stage.metrics = metrics or {}
        stage.error_count = max(0, error_count)
        pipeline_run.error_count += stage.error_count
        pipeline_run.updated_at = now

    @staticmethod
    def fail_stage(
        session: Session,
        pipeline_run: PipelineRun,
        stage: PipelineRunStage,
        failure_reason: str,
    ) -> None:
        now = _now()
        stage.status = PipelineRunStageStatus.FAILED
        stage.completed_at = now
        stage.error_count = max(1, stage.error_count)
        stage.failure_reason = sanitize_pipeline_error_message(failure_reason)
        pipeline_run.error_count += stage.error_count
        pipeline_run.updated_at = now

    @staticmethod
    def skip_stage(
        session: Session,
        pipeline_run: PipelineRun,
        stage: PipelineRunStage,
        reason: str,
        metrics: dict[str, Any] | None = None,
    ) -> None:
        now = _now()
        stage.status = PipelineRunStageStatus.SKIPPED
        stage.completed_at = now
        stage.metrics = metrics or {}
        stage.error_count = 0
        stage.failure_reason = sanitize_pipeline_error_message(reason)
        pipeline_run.updated_at = now

    @staticmethod
    def update_metrics(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        urls_discovered: int | None = None,
        urls_processed: int | None = None,
        pdfs_discovered: int | None = None,
        pdfs_parsed: int | None = None,
        pages_sent_to_llm: int | None = None,
        provider: str | None = None,
        model: str | None = None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        thinking_tokens: int | None = None,
        total_tokens: int | None = None,
        estimated_cost: Decimal | None = None,
        cost_currency: str | None = None,
        result_summary: dict[str, Any] | None = None,
    ) -> None:
        values = {
            "urls_discovered": urls_discovered,
            "urls_processed": urls_processed,
            "pdfs_discovered": pdfs_discovered,
            "pdfs_parsed": pdfs_parsed,
            "pages_sent_to_llm": pages_sent_to_llm,
            "provider": provider,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "thinking_tokens": thinking_tokens,
            "total_tokens": total_tokens,
            "estimated_cost": estimated_cost,
            "cost_currency": cost_currency,
            "result_summary": result_summary,
        }
        for field, value in values.items():
            if value is not None:
                setattr(pipeline_run, field, value)
        pipeline_run.updated_at = _now()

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
