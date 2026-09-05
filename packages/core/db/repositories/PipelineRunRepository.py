from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Select, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.PipelineRunStage import PipelineRunStage
from packages.core.db.repositories.BaseRepository import BaseRepository
from packages.core.pipeline_runs import (
    ACTIVE_PIPELINE_RUN_STATUSES,
    CompletionNotificationStatus,
    PipelineRunCancellationReason,
    PipelineRunFailureCode,
    PipelineRunStatus,
    PipelineRunStageStatus,
    PipelineRunTransitionResult,
    is_terminal_pipeline_run_status,
    sanitize_pipeline_error_message,
    sanitize_pipeline_error_type,
    validate_pipeline_run_transition,
)


@dataclass(frozen=True)
class PipelineRunCreationResult:
    pipeline_run: PipelineRun
    created: bool
    replayed: bool = False


class PipelineRunRepository(BaseRepository[PipelineRun]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
        *,
        for_update: bool = False,
    ) -> PipelineRun | None:
        stmt: Select[tuple[PipelineRun]] = select(PipelineRun).where(
            PipelineRun.id == entity_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return session.scalar(stmt)

    @staticmethod
    def find_by_idempotency_key(
        session: Session,
        project_id: UUID,
        pipeline_name: str,
        idempotency_key: str,
    ) -> PipelineRun | None:
        return session.scalar(
            select(PipelineRun).where(
                PipelineRun.project_id == project_id,
                PipelineRun.pipeline_name == pipeline_name,
                PipelineRun.idempotency_key == idempotency_key,
            )
        )

    @staticmethod
    def find_active(
        session: Session,
        project_id: UUID,
        pipeline_name: str,
    ) -> PipelineRun | None:
        return session.scalar(
            select(PipelineRun)
            .where(
                PipelineRun.project_id == project_id,
                PipelineRun.pipeline_name == pipeline_name,
                PipelineRun.status.in_(ACTIVE_PIPELINE_RUN_STATUSES),
            )
            .order_by(PipelineRun.created_at)
            .limit(1)
        )

    @staticmethod
    def create_pending_submission_atomic(
        session: Session,
        pipeline_name: str,
        project_id: UUID,
        config_snapshot: dict[str, Any] | None = None,
        idempotency_key: str | None = None,
        triggered_by_user_id: UUID | None = None,
        *,
        root_run_id: UUID | None = None,
        retry_of_run_id: UUID | None = None,
        attempt_number: int = 1,
    ) -> PipelineRunCreationResult:
        if idempotency_key:
            replay = PipelineRunRepository.find_by_idempotency_key(
                session, project_id, pipeline_name, idempotency_key
            )
            if replay is not None:
                return PipelineRunCreationResult(replay, created=False, replayed=True)

        run_id = uuid4()
        pipeline_run = PipelineRun(
            id=run_id,
            root_run_id=root_run_id or run_id,
            retry_of_run_id=retry_of_run_id,
            attempt_number=attempt_number,
            pipeline_name=pipeline_name,
            status=PipelineRunStatus.PENDING_SUBMISSION,
            project_id=project_id,
            config_snapshot=config_snapshot or {},
            idempotency_key=idempotency_key,
            triggered_by_user_id=triggered_by_user_id,
            next_submission_at=_now(),
        )
        try:
            with session.begin_nested():
                session.add(pipeline_run)
                session.flush()
        except IntegrityError:
            if idempotency_key:
                replay = PipelineRunRepository.find_by_idempotency_key(
                    session, project_id, pipeline_name, idempotency_key
                )
                if replay is not None:
                    return PipelineRunCreationResult(replay, created=False, replayed=True)
            active = PipelineRunRepository.find_active(session, project_id, pipeline_name)
            if active is None:
                raise
            return PipelineRunCreationResult(active, created=False, replayed=False)

        return PipelineRunCreationResult(pipeline_run, created=True)

    @staticmethod
    def create_queued(
        session: Session,
        pipeline_name: str,
        project_id: UUID | None = None,
        config_snapshot: dict[str, Any] | None = None,
        triggered_by_user_id: UUID | None = None,
    ) -> PipelineRun:
        run_id = uuid4()
        pipeline_run = PipelineRun(
            id=run_id,
            root_run_id=run_id,
            pipeline_name=pipeline_name,
            status=PipelineRunStatus.QUEUED,
            project_id=project_id,
            triggered_by_user_id=triggered_by_user_id,
            config_snapshot=config_snapshot or {},
            attempt_number=1,
            submission_attempts=0,
            reconcile_failures=0,
            stale_observations=0,
            retryable=True,
        )
        session.add(pipeline_run)
        return pipeline_run

    @staticmethod
    def find_retry_for(session: Session, pipeline_run_id: UUID) -> PipelineRun | None:
        return session.scalar(
            select(PipelineRun).where(PipelineRun.retry_of_run_id == pipeline_run_id)
        )

    @staticmethod
    def create_retry_attempt_atomic(
        session: Session,
        pipeline_run_id: UUID,
        *,
        now: datetime | None = None,
        max_attempts: int = 3,
    ) -> PipelineRunCreationResult:
        timestamp = now or _now()
        parent = PipelineRunRepository.find_by_id(
            session, pipeline_run_id, for_update=True
        )
        if parent is None:
            raise LookupError("Pipeline run not found")

        existing = PipelineRunRepository.find_retry_for(session, parent.id)
        if existing is not None:
            return PipelineRunCreationResult(existing, created=False, replayed=True)
        if parent.status != PipelineRunStatus.FAILED:
            raise ValueError("Only failed pipeline runs can be retried")
        if not parent.retryable:
            raise ValueError("Pipeline run failure is not retryable")
        if parent.attempt_number >= max_attempts:
            raise ValueError("Maximum pipeline run attempts exhausted")
        retry_not_before = _as_utc(parent.retry_not_before)
        if retry_not_before and retry_not_before > timestamp:
            raise RuntimeError("Pipeline run retry backoff has not elapsed")
        if parent.project_id is None:
            raise ValueError("Project-scoped pipeline run is required for retry")

        return PipelineRunRepository.create_pending_submission_atomic(
            session=session,
            pipeline_name=parent.pipeline_name,
            project_id=parent.project_id,
            config_snapshot=dict(parent.config_snapshot or {}),
            root_run_id=parent.root_run_id,
            retry_of_run_id=parent.id,
            attempt_number=parent.attempt_number + 1,
            triggered_by_user_id=parent.triggered_by_user_id,
        )

    @staticmethod
    def claim_submission(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        now: datetime | None = None,
        lease_seconds: int = 120,
        max_attempts: int = 6,
    ) -> bool:
        timestamp = now or _now()
        if pipeline_run.status not in {
            PipelineRunStatus.PENDING_SUBMISSION,
            PipelineRunStatus.CANCELLING,
        }:
            return False
        if pipeline_run.prefect_flow_run_id is not None:
            return False
        next_submission_at = _as_utc(pipeline_run.next_submission_at)
        lease_until = _as_utc(pipeline_run.submission_lease_until)
        if next_submission_at and next_submission_at > timestamp:
            return False
        if lease_until and lease_until > timestamp:
            return False
        if pipeline_run.submission_attempts >= max_attempts:
            if pipeline_run.status == PipelineRunStatus.PENDING_SUBMISSION:
                PipelineRunRepository.record_failure(
                    session,
                    pipeline_run,
                    error_type="SubmissionError",
                    error_message="Prefect submission attempts exhausted",
                    failure_code=PipelineRunFailureCode.SUBMISSION_EXHAUSTED.value,
                    retryable=True,
                )
            return False
        pipeline_run.submission_attempts += 1
        pipeline_run.submission_lease_until = timestamp + timedelta(seconds=lease_seconds)
        pipeline_run.updated_at = timestamp
        return True

    @staticmethod
    def complete_submission(
        session: Session,
        pipeline_run: PipelineRun,
        prefect_flow_run_id: str,
        *,
        now: datetime | None = None,
    ) -> PipelineRunTransitionResult:
        timestamp = now or _now()
        if (
            pipeline_run.prefect_flow_run_id is not None
            and pipeline_run.prefect_flow_run_id != prefect_flow_run_id
        ):
            raise ValueError(
                f"Pipeline run {pipeline_run.id} is already attached to a different Prefect run"
            )
        pipeline_run.prefect_flow_run_id = prefect_flow_run_id
        pipeline_run.submission_lease_until = None
        pipeline_run.next_submission_at = None
        pipeline_run.updated_at = timestamp
        if pipeline_run.status == PipelineRunStatus.PENDING_SUBMISSION:
            return PipelineRunRepository.transition_status(
                session, pipeline_run, PipelineRunStatus.QUEUED, timestamp
            )
        return PipelineRunTransitionResult.UNCHANGED

    @staticmethod
    def release_submission_claim(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        now: datetime | None = None,
    ) -> None:
        timestamp = now or _now()
        delay = min(900, 30 * (2 ** max(0, pipeline_run.submission_attempts - 1)))
        pipeline_run.submission_lease_until = None
        pipeline_run.next_submission_at = timestamp + timedelta(seconds=delay)
        pipeline_run.updated_at = timestamp

    @staticmethod
    def request_cancellation(
        session: Session,
        pipeline_run: PipelineRun,
        reason: PipelineRunCancellationReason,
        *,
        now: datetime | None = None,
    ) -> PipelineRunTransitionResult:
        timestamp = now or _now()
        if pipeline_run.status == PipelineRunStatus.CANCELLED:
            return PipelineRunTransitionResult.UNCHANGED
        if is_terminal_pipeline_run_status(pipeline_run.status):
            raise ValueError(f"Pipeline run is not cancellable from {pipeline_run.status.value}")
        if pipeline_run.cancellation_requested_at is None:
            pipeline_run.cancellation_requested_at = timestamp
            pipeline_run.cancellation_reason = reason
        if (
            pipeline_run.status == PipelineRunStatus.PENDING_SUBMISSION
            and pipeline_run.submission_attempts == 0
            and pipeline_run.prefect_flow_run_id is None
        ):
            return PipelineRunRepository.transition_status(
                session, pipeline_run, PipelineRunStatus.CANCELLED, timestamp
            )
        return PipelineRunRepository.transition_status(
            session, pipeline_run, PipelineRunStatus.CANCELLING, timestamp
        )

    @staticmethod
    def record_heartbeat(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        now: datetime | None = None,
    ) -> None:
        if pipeline_run.status not in {
            PipelineRunStatus.QUEUED,
            PipelineRunStatus.RUNNING,
        }:
            return
        timestamp = now or _now()
        pipeline_run.heartbeat_at = timestamp
        pipeline_run.updated_at = timestamp

    @staticmethod
    def claim_reconciliation_batch(
        session: Session,
        *,
        now: datetime | None = None,
        limit: int = 100,
        lease_seconds: int = 120,
    ) -> list[PipelineRun]:
        timestamp = now or _now()
        stmt = (
            select(PipelineRun)
            .where(
                PipelineRun.status.in_(ACTIVE_PIPELINE_RUN_STATUSES),
                or_(
                    PipelineRun.reconcile_lease_until.is_(None),
                    PipelineRun.reconcile_lease_until <= timestamp,
                ),
            )
            .order_by(PipelineRun.updated_at)
            .limit(max(1, min(limit, 500)))
            .with_for_update(skip_locked=True)
        )
        runs = list(session.scalars(stmt).all())
        lease_until = timestamp + timedelta(seconds=lease_seconds)
        for run in runs:
            run.reconcile_lease_until = lease_until
        return runs

    @staticmethod
    def find_completion_notification_candidates(
        session: Session,
        *,
        now: datetime | None = None,
        limit: int = 100,
    ) -> list[UUID]:
        timestamp = now or _now()
        stmt = (
            select(PipelineRun.id)
            .where(
                PipelineRun.status == PipelineRunStatus.SUCCEEDED,
                PipelineRun.completion_notification_status.in_(
                    {
                        CompletionNotificationStatus.PENDING,
                        CompletionNotificationStatus.SENDING,
                        CompletionNotificationStatus.FAILED,
                    }
                ),
                or_(
                    PipelineRun.completion_notification_lease_until.is_(None),
                    PipelineRun.completion_notification_lease_until <= timestamp,
                ),
            )
            .order_by(PipelineRun.completed_at, PipelineRun.updated_at)
            .limit(max(1, min(limit, 500)))
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def claim_completion_notification(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        now: datetime | None = None,
        lease_seconds: int = 120,
        max_attempts: int = 3,
    ) -> bool:
        timestamp = now or _now()
        if pipeline_run.status != PipelineRunStatus.SUCCEEDED:
            return False
        if pipeline_run.completion_notification_status not in {
            CompletionNotificationStatus.PENDING,
            CompletionNotificationStatus.SENDING,
            CompletionNotificationStatus.FAILED,
        }:
            return False
        lease_until = _as_utc(pipeline_run.completion_notification_lease_until)
        if lease_until and lease_until > timestamp:
            return False
        if pipeline_run.completion_notification_attempts >= max_attempts:
            return False
        pipeline_run.completion_notification_status = CompletionNotificationStatus.SENDING
        pipeline_run.completion_notification_attempts += 1
        pipeline_run.completion_notification_lease_until = timestamp + timedelta(
            seconds=lease_seconds
        )
        pipeline_run.updated_at = timestamp
        return True

    @staticmethod
    def mark_completion_notification_sent(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        now: datetime | None = None,
    ) -> None:
        timestamp = now or _now()
        pipeline_run.completion_notification_status = CompletionNotificationStatus.SENT
        pipeline_run.completion_notification_sent_at = timestamp
        pipeline_run.completion_notification_lease_until = None
        pipeline_run.completion_notification_last_error = None
        pipeline_run.updated_at = timestamp

    @staticmethod
    def mark_completion_notification_skipped(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        now: datetime | None = None,
    ) -> None:
        timestamp = now or _now()
        pipeline_run.completion_notification_status = CompletionNotificationStatus.SKIPPED
        pipeline_run.completion_notification_lease_until = None
        pipeline_run.completion_notification_last_error = None
        pipeline_run.updated_at = timestamp

    @staticmethod
    def record_completion_notification_failure(
        session: Session,
        pipeline_run: PipelineRun,
        error_message: str | None,
        *,
        now: datetime | None = None,
    ) -> None:
        timestamp = now or _now()
        pipeline_run.completion_notification_status = CompletionNotificationStatus.FAILED
        pipeline_run.completion_notification_lease_until = None
        pipeline_run.completion_notification_last_error = sanitize_pipeline_error_message(
            error_message
        )
        pipeline_run.updated_at = timestamp

    @staticmethod
    def record_prefect_observation(
        session: Session,
        pipeline_run: PipelineRun,
        prefect_state: str,
        *,
        now: datetime | None = None,
    ) -> None:
        timestamp = now or _now()
        pipeline_run.last_prefect_state = prefect_state[:32]
        pipeline_run.last_prefect_state_at = timestamp
        pipeline_run.last_reconciled_at = timestamp
        pipeline_run.reconcile_failures = 0
        pipeline_run.reconcile_lease_until = None
        pipeline_run.updated_at = timestamp

    @staticmethod
    def record_reconcile_failure(
        session: Session,
        pipeline_run: PipelineRun,
        *,
        now: datetime | None = None,
    ) -> None:
        timestamp = now or _now()
        pipeline_run.reconcile_failures += 1
        pipeline_run.last_reconciled_at = timestamp
        delay = min(900, 30 * (2 ** max(0, pipeline_run.reconcile_failures - 1)))
        pipeline_run.reconcile_lease_until = timestamp + timedelta(seconds=delay)
        pipeline_run.updated_at = timestamp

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
            .options(selectinload(PipelineRun.stages))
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
    ) -> PipelineRunTransitionResult:
        return _apply_status_transition(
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
        *,
        failure_code: str | None = None,
        retryable: bool = True,
    ) -> PipelineRunTransitionResult:
        result = PipelineRunTransitionResult.UNCHANGED
        if pipeline_run.status != PipelineRunStatus.FAILED:
            if is_terminal_pipeline_run_status(pipeline_run.status):
                return result
            result = _apply_status_transition(
                pipeline_run=pipeline_run,
                new_status=PipelineRunStatus.FAILED,
                transitioned_at=transitioned_at,
            )

        pipeline_run.error_type = sanitize_pipeline_error_type(error_type)
        pipeline_run.error_message = sanitize_pipeline_error_message(error_message)
        pipeline_run.failure_code = failure_code
        pipeline_run.retryable = retryable
        if pipeline_run.attempt_number < 3:
            pipeline_run.retry_not_before = (transitioned_at or _now()) + timedelta(
                seconds=60 * (2 ** max(0, pipeline_run.attempt_number - 1))
            )
        pipeline_run.updated_at = transitioned_at or _now()
        return result


def _apply_status_transition(
    pipeline_run: PipelineRun,
    new_status: PipelineRunStatus,
    transitioned_at: datetime | None = None,
) -> PipelineRunTransitionResult:
    previous_status = pipeline_run.status
    if previous_status == new_status:
        return PipelineRunTransitionResult.UNCHANGED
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
        pipeline_run.submission_lease_until = None
        pipeline_run.reconcile_lease_until = None

    if new_status == PipelineRunStatus.SUCCEEDED:
        pipeline_run.completion_notification_status = CompletionNotificationStatus.PENDING
        pipeline_run.completion_notification_attempts = 0
        pipeline_run.completion_notification_lease_until = None
        pipeline_run.completion_notification_sent_at = None
        pipeline_run.completion_notification_last_error = None

    return PipelineRunTransitionResult.CHANGED


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
