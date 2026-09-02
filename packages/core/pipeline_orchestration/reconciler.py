from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from uuid import UUID

from infra.db.session import get_session
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.logging import get_logger
from packages.core.pipeline_orchestration.prefect_gateway import (
    PrefectFlowRunNotFound,
    PrefectFlowRunSnapshot,
    normalize_prefect_state,
    read_flow_run,
    request_cancellation,
    submit_deployment,
)
from packages.core.pipeline_orchestration.completion_notifications import (
    deliver_pending_completion_notifications,
    deliver_pipeline_completion_notification,
)
from packages.core.pipeline_runs import (
    PipelineRunCancellationReason,
    PipelineRunFailureCode,
    PipelineRunStatus,
    sanitized_pipeline_exception_type,
)

logger = get_logger(__name__)

DEFAULT_RECONCILE_BATCH_SIZE = 100
DEFAULT_QUEUED_STALE_SECONDS = 30 * 60
DEFAULT_RUNNING_STALE_SECONDS = 10 * 60


def reconcile_pipeline_runs(*, now: datetime | None = None) -> dict[str, int]:
    timestamp = now or _now()
    batch_size = _env_int("PIPELINE_RECONCILE_BATCH_SIZE", DEFAULT_RECONCILE_BATCH_SIZE)
    with get_session() as session:
        claimed = PipelineRunRepository.claim_reconciliation_batch(
            session, now=timestamp, limit=batch_size
        )
        run_ids = [run.id for run in claimed]

    result = {
        "claimed": len(run_ids),
        "reconciled": 0,
        "deferred": 0,
        "failed": 0,
        "notifications_sent": 0,
    }
    for run_id in run_ids:
        try:
            if reconcile_pipeline_run(run_id, now=timestamp):
                result["reconciled"] += 1
            else:
                result["deferred"] += 1
        except Exception as exc:
            result["failed"] += 1
            logger.exception(
                "pipeline_run_reconciliation_failed",
                extra={
                    "pipeline_run_id": str(run_id),
                    "error_type": sanitized_pipeline_exception_type(exc),
                },
            )
            with get_session() as session:
                pipeline_run = PipelineRunRepository.find_by_id(
                    session, run_id, for_update=True
                )
                if pipeline_run is not None:
                    PipelineRunRepository.record_reconcile_failure(
                        session, pipeline_run, now=timestamp
                    )
    result["notifications_sent"] = deliver_pending_completion_notifications(
        limit=batch_size
    )
    return result


def reconcile_pipeline_run(run_id: UUID, *, now: datetime | None = None) -> bool:
    timestamp = now or _now()
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id)
        if pipeline_run is None:
            return True
        status = pipeline_run.status
        prefect_id = pipeline_run.prefect_flow_run_id

    if status == PipelineRunStatus.PENDING_SUBMISSION and prefect_id is None:
        return submit_pending_pipeline_run(run_id, now=timestamp)
    if status == PipelineRunStatus.CANCELLING and prefect_id is None:
        return submit_pending_pipeline_run(run_id, now=timestamp)
    if prefect_id is None:
        return _record_missing_prefect_id(run_id, now=timestamp)

    try:
        snapshot = read_flow_run(UUID(prefect_id))
    except PrefectFlowRunNotFound:
        return _handle_prefect_not_found(run_id, now=timestamp)
    except Exception:
        with get_session() as session:
            pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
            if pipeline_run is not None:
                PipelineRunRepository.record_reconcile_failure(
                    session, pipeline_run, now=timestamp
                )
        return False

    cancellation_id = _apply_prefect_snapshot(run_id, snapshot, now=timestamp)
    if normalize_prefect_state(snapshot) == "COMPLETED":
        deliver_pipeline_completion_notification(run_id)
    if cancellation_id is not None:
        try:
            request_cancellation(cancellation_id)
        except PrefectFlowRunNotFound:
            return _handle_prefect_not_found(run_id, now=timestamp)
        except Exception:
            return False
    return True


def submit_pending_pipeline_run(run_id: UUID, *, now: datetime | None = None) -> bool:
    timestamp = now or _now()
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
        if pipeline_run is None:
            return True
        if not PipelineRunRepository.claim_submission(session, pipeline_run, now=timestamp):
            return pipeline_run.prefect_flow_run_id is not None
        config = dict(pipeline_run.config_snapshot or {})
        config["pipeline_run_id"] = str(pipeline_run.id)
        pipeline_name = pipeline_run.pipeline_name

    deployment_name = os.getenv(
        "PROJECT_ANALYSIS_DEPLOYMENT_NAME",
        "project-analysis-flow/project-analysis",
    )
    try:
        prefect_id = submit_deployment(
            deployment_name=deployment_name,
            pipeline_run_id=run_id,
            parameters=config,
        )
    except Exception:
        with get_session() as session:
            pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
            if pipeline_run is not None:
                PipelineRunRepository.release_submission_claim(
                    session, pipeline_run, now=timestamp
                )
        return False

    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
        if pipeline_run is None:
            return True
        PipelineRunRepository.complete_submission(
            session, pipeline_run, prefect_id, now=timestamp
        )
        cancellation_needed = pipeline_run.status == PipelineRunStatus.CANCELLING

    logger.info(
        "pipeline_run_submission_reconciled",
        extra={
            "pipeline_run_id": str(run_id),
            "pipeline_name": pipeline_name,
            "prefect_flow_run_id": prefect_id,
        },
    )
    if cancellation_needed:
        try:
            request_cancellation(UUID(prefect_id))
        except Exception:
            return False
    return True


def _apply_prefect_snapshot(
    run_id: UUID,
    snapshot: PrefectFlowRunSnapshot,
    *,
    now: datetime,
) -> UUID | None:
    prefect_state = normalize_prefect_state(snapshot)
    cancellation_id: UUID | None = None
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
        if pipeline_run is None:
            return None
        PipelineRunRepository.record_prefect_observation(
            session, pipeline_run, prefect_state, now=now
        )

        if prefect_state in {"COMPLETED"}:
            if pipeline_run.status == PipelineRunStatus.PENDING_SUBMISSION:
                PipelineRunRepository.transition_status(
                    session, pipeline_run, PipelineRunStatus.RUNNING, now
                )
            PipelineRunRepository.transition_status(
                session, pipeline_run, PipelineRunStatus.SUCCEEDED, now
            )
        elif prefect_state in {"FAILED", "CRASHED"}:
            failure_code = (
                PipelineRunFailureCode.PREFECT_CRASHED.value
                if prefect_state == "CRASHED"
                else PipelineRunFailureCode.PREFECT_FAILED.value
            )
            PipelineRunRepository.record_failure(
                session,
                pipeline_run,
                error_type=f"Prefect{prefect_state.title()}",
                error_message=f"Prefect flow run entered {prefect_state}",
                transitioned_at=now,
                failure_code=failure_code,
                retryable=True,
            )
        elif prefect_state == "CANCELLED":
            if pipeline_run.cancellation_reason == PipelineRunCancellationReason.STALE_TIMEOUT:
                PipelineRunRepository.record_failure(
                    session,
                    pipeline_run,
                    error_type="PipelineRunTimeout",
                    error_message="Pipeline run was cancelled after becoming stale",
                    transitioned_at=now,
                    failure_code=PipelineRunFailureCode.STALE_TIMEOUT.value,
                    retryable=True,
                )
            else:
                PipelineRunRepository.transition_status(
                    session, pipeline_run, PipelineRunStatus.CANCELLED, now
                )
        elif prefect_state == "RUNNING":
            if pipeline_run.status in {
                PipelineRunStatus.PENDING_SUBMISSION,
                PipelineRunStatus.QUEUED,
            }:
                PipelineRunRepository.transition_status(
                    session, pipeline_run, PipelineRunStatus.RUNNING, now
                )
                pipeline_run.heartbeat_at = pipeline_run.heartbeat_at or snapshot.start_time or now
            if pipeline_run.status == PipelineRunStatus.CANCELLING:
                cancellation_id = snapshot.id
            elif _heartbeat_is_stale(pipeline_run, now):
                pipeline_run.stale_observations += 1
                if pipeline_run.stale_observations >= 2:
                    PipelineRunRepository.request_cancellation(
                        session,
                        pipeline_run,
                        PipelineRunCancellationReason.STALE_TIMEOUT,
                        now=now,
                    )
                    cancellation_id = snapshot.id
            else:
                pipeline_run.stale_observations = 0
        elif prefect_state in {"SCHEDULED", "PENDING", "LATE", "PAUSED"}:
            if pipeline_run.status == PipelineRunStatus.CANCELLING:
                cancellation_id = snapshot.id
            elif _queued_is_stale(pipeline_run, snapshot, now):
                PipelineRunRepository.request_cancellation(
                    session,
                    pipeline_run,
                    PipelineRunCancellationReason.STALE_TIMEOUT,
                    now=now,
                )
                cancellation_id = snapshot.id
        elif prefect_state == "CANCELLING":
            if pipeline_run.status != PipelineRunStatus.CANCELLING:
                PipelineRunRepository.request_cancellation(
                    session,
                    pipeline_run,
                    PipelineRunCancellationReason.USER,
                    now=now,
                )
    return cancellation_id


def _handle_prefect_not_found(run_id: UUID, *, now: datetime) -> bool:
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
        if pipeline_run is None:
            return True
        if pipeline_run.status == PipelineRunStatus.QUEUED:
            pipeline_run.prefect_flow_run_id = None
            pipeline_run.next_submission_at = now
            PipelineRunRepository.transition_status(
                session, pipeline_run, PipelineRunStatus.PENDING_SUBMISSION, now
            )
        elif pipeline_run.status == PipelineRunStatus.RUNNING:
            PipelineRunRepository.record_failure(
                session,
                pipeline_run,
                error_type="PrefectFlowRunNotFound",
                error_message="Prefect flow run no longer exists",
                transitioned_at=now,
                failure_code=PipelineRunFailureCode.PREFECT_RUN_MISSING.value,
                retryable=True,
            )
        elif pipeline_run.status == PipelineRunStatus.CANCELLING:
            target = (
                PipelineRunStatus.FAILED
                if pipeline_run.cancellation_reason
                == PipelineRunCancellationReason.STALE_TIMEOUT
                else PipelineRunStatus.CANCELLED
            )
            if target == PipelineRunStatus.FAILED:
                PipelineRunRepository.record_failure(
                    session,
                    pipeline_run,
                    error_type="PrefectFlowRunNotFound",
                    error_message="Prefect flow run disappeared during stale-run cancellation",
                    transitioned_at=now,
                    failure_code=PipelineRunFailureCode.PREFECT_RUN_MISSING.value,
                    retryable=True,
                )
            else:
                PipelineRunRepository.transition_status(session, pipeline_run, target, now)
        pipeline_run.reconcile_lease_until = None
    return True


def _record_missing_prefect_id(run_id: UUID, *, now: datetime) -> bool:
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
        if pipeline_run is None:
            return True
        if pipeline_run.status == PipelineRunStatus.RUNNING:
            PipelineRunRepository.record_failure(
                session,
                pipeline_run,
                error_type="MissingPrefectFlowRunId",
                error_message="Running pipeline has no Prefect flow run ID",
                transitioned_at=now,
                failure_code=PipelineRunFailureCode.PREFECT_RUN_MISSING.value,
                retryable=True,
            )
        pipeline_run.reconcile_lease_until = None
    return True


def _heartbeat_is_stale(pipeline_run: PipelineRun, now: datetime) -> bool:
    threshold = _env_int("PIPELINE_RUNNING_STALE_SECONDS", DEFAULT_RUNNING_STALE_SECONDS)
    # Legacy RUNNING rows may predate the dedicated heartbeat column. Their immutable
    # started/created timestamp provides a conservative adoption baseline until a worker
    # emits its first heartbeat.
    reference = pipeline_run.heartbeat_at or pipeline_run.started_at or pipeline_run.created_at
    return _as_utc(reference) <= now - timedelta(seconds=threshold)


def _queued_is_stale(
    pipeline_run: PipelineRun,
    snapshot: PrefectFlowRunSnapshot,
    now: datetime,
) -> bool:
    threshold = _env_int("PIPELINE_QUEUED_STALE_SECONDS", DEFAULT_QUEUED_STALE_SECONDS)
    reference = snapshot.expected_start_time or pipeline_run.created_at
    return _as_utc(reference) <= now - timedelta(seconds=threshold)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _env_int(name: str, default: int) -> int:
    try:
        return max(1, int(os.getenv(name, str(default))))
    except ValueError:
        return default


def _now() -> datetime:
    return datetime.now(timezone.utc)
