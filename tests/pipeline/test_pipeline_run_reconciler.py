from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.pipeline_orchestration.prefect_gateway import PrefectFlowRunSnapshot
from packages.core.pipeline_orchestration.reconciler import reconcile_pipeline_run
from packages.core.pipeline_runs import (
    PipelineRunCancellationReason,
    PipelineRunStatus,
)


@contextmanager
def _session_context(session):
    yield session
    session.flush()


def _snapshot(state: str) -> PrefectFlowRunSnapshot:
    now = datetime.now(timezone.utc)
    return PrefectFlowRunSnapshot(
        id=uuid4(),
        state_type=state,
        state_name=state.title(),
        expected_start_time=now,
        start_time=now,
        end_time=now if state in {"COMPLETED", "FAILED", "CANCELLED"} else None,
    )


def _running_pipeline(db_session, *, state: PipelineRunStatus = PipelineRunStatus.RUNNING):
    pipeline_run = PipelineRunRepository.create_queued(
        db_session, "project-analysis", project_id=uuid4()
    )
    pipeline_run.prefect_flow_run_id = str(uuid4())
    if state == PipelineRunStatus.RUNNING:
        PipelineRunRepository.transition_status(
            db_session, pipeline_run, PipelineRunStatus.RUNNING
        )
    pipeline_run.heartbeat_at = datetime.now(timezone.utc)
    db_session.flush()
    return pipeline_run


def test_reconciler_mirrors_prefect_completion(db_session, mocker) -> None:
    pipeline_run = _running_pipeline(db_session)
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.read_flow_run",
        return_value=_snapshot("COMPLETED"),
    )

    assert reconcile_pipeline_run(pipeline_run.id) is True
    assert pipeline_run.status == PipelineRunStatus.SUCCEEDED


def test_reconciler_dispatches_completed_pipeline_notification(db_session, mocker) -> None:
    pipeline_run = _running_pipeline(db_session)
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.read_flow_run",
        return_value=_snapshot("COMPLETED"),
    )
    notification = mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.deliver_pipeline_completion_notification"
    )

    assert reconcile_pipeline_run(pipeline_run.id) is True
    notification.assert_called_once_with(pipeline_run.id)


def test_prefect_unreachable_preserves_active_state(db_session, mocker) -> None:
    pipeline_run = _running_pipeline(db_session)
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.read_flow_run",
        side_effect=RuntimeError("Prefect unavailable"),
    )

    assert reconcile_pipeline_run(pipeline_run.id) is False
    assert pipeline_run.status == PipelineRunStatus.RUNNING
    assert pipeline_run.reconcile_failures == 1


def test_two_stale_heartbeat_observations_request_cancellation(db_session, mocker) -> None:
    pipeline_run = _running_pipeline(db_session)
    now = datetime.now(timezone.utc)
    pipeline_run.heartbeat_at = now - timedelta(minutes=20)
    snapshot = _snapshot("RUNNING")
    snapshot = PrefectFlowRunSnapshot(
        id=uuid4(),
        state_type=snapshot.state_type,
        state_name=snapshot.state_name,
        expected_start_time=snapshot.expected_start_time,
        start_time=snapshot.start_time,
        end_time=None,
    )
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.read_flow_run",
        return_value=snapshot,
    )
    cancel = mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.request_cancellation"
    )

    reconcile_pipeline_run(pipeline_run.id, now=now)
    assert pipeline_run.status == PipelineRunStatus.RUNNING
    assert pipeline_run.stale_observations == 1

    reconcile_pipeline_run(pipeline_run.id, now=now + timedelta(minutes=1))
    assert pipeline_run.status == PipelineRunStatus.CANCELLING
    assert pipeline_run.cancellation_reason == PipelineRunCancellationReason.STALE_TIMEOUT
    cancel.assert_called_once_with(snapshot.id)


def test_user_cancellation_converges_idempotently(db_session, mocker) -> None:
    pipeline_run = _running_pipeline(db_session)
    PipelineRunRepository.request_cancellation(
        db_session, pipeline_run, PipelineRunCancellationReason.USER
    )
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    mocker.patch(
        "packages.core.pipeline_orchestration.reconciler.read_flow_run",
        return_value=_snapshot("CANCELLED"),
    )

    assert reconcile_pipeline_run(pipeline_run.id) is True
    assert reconcile_pipeline_run(pipeline_run.id) is True
    assert pipeline_run.status == PipelineRunStatus.CANCELLED
