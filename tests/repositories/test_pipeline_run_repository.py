from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

import packages.core.db.models  # noqa: F401
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.pipeline_runs import (
    CompletionNotificationStatus,
    InvalidPipelineRunTransitionError,
    PipelineRunCancellationReason,
    PipelineRunStatus,
    PipelineRunStageStatus,
    PipelineRunTransitionResult,
)


class TestPipelineRunRepository:
    def test_status_transition_is_idempotent(self, db_session) -> None:
        pipeline_run = PipelineRunRepository.create_queued(db_session, "project-analysis")

        result = PipelineRunRepository.transition_status(
            db_session, pipeline_run, PipelineRunStatus.QUEUED
        )

        assert result == PipelineRunTransitionResult.UNCHANGED

    def test_atomic_creation_replays_key_and_rejects_competing_active_run(
        self, db_session
    ) -> None:
        project_id = uuid4()
        first = PipelineRunRepository.create_pending_submission_atomic(
            db_session,
            "project-analysis",
            project_id,
            idempotency_key="request-1",
        )
        replay = PipelineRunRepository.create_pending_submission_atomic(
            db_session,
            "project-analysis",
            project_id,
            idempotency_key="request-1",
        )
        conflict = PipelineRunRepository.create_pending_submission_atomic(
            db_session,
            "project-analysis",
            project_id,
            idempotency_key="request-2",
        )

        assert first.created is True
        assert replay.replayed is True
        assert replay.pipeline_run.id == first.pipeline_run.id
        assert conflict.created is False
        assert conflict.replayed is False
        assert conflict.pipeline_run.id == first.pipeline_run.id

    def test_cancel_before_first_submission_is_immediately_terminal(self, db_session) -> None:
        creation = PipelineRunRepository.create_pending_submission_atomic(
            db_session, "project-analysis", uuid4()
        )

        PipelineRunRepository.request_cancellation(
            db_session,
            creation.pipeline_run,
            PipelineRunCancellationReason.USER,
        )

        assert creation.pipeline_run.status == PipelineRunStatus.CANCELLED

    def test_retry_creates_one_child_attempt(self, db_session) -> None:
        parent = PipelineRunRepository.create_queued(
            db_session, "project-analysis", project_id=uuid4()
        )
        PipelineRunRepository.record_failure(
            db_session, parent, "RuntimeError", "temporary failure"
        )
        db_session.flush()
        retry_time = datetime.now(timezone.utc) + timedelta(minutes=2)

        child = PipelineRunRepository.create_retry_attempt_atomic(
            db_session, parent.id, now=retry_time
        )
        replay = PipelineRunRepository.create_retry_attempt_atomic(
            db_session, parent.id, now=retry_time
        )

        assert child.created is True
        assert child.pipeline_run.attempt_number == 2
        assert child.pipeline_run.root_run_id == parent.root_run_id
        assert replay.replayed is True
        assert replay.pipeline_run.id == child.pipeline_run.id

    def test_stage_lifecycle_updates_run_metrics(self, db_session) -> None:
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            config_snapshot={"discovery_limit": 20},
        )
        stage = PipelineRunRepository.start_stage(
            session=db_session,
            pipeline_run=pipeline_run,
            stage_name="discovery",
        )
        PipelineRunRepository.complete_stage(
            session=db_session,
            pipeline_run=pipeline_run,
            stage=stage,
            metrics={"discovered_url_count": 12},
        )
        PipelineRunRepository.update_metrics(
            session=db_session,
            pipeline_run=pipeline_run,
            urls_discovered=12,
        )

        assert stage.status == PipelineRunStageStatus.SUCCEEDED
        assert stage.metrics == {"discovered_url_count": 12}
        assert pipeline_run.current_stage == "discovery"
        assert pipeline_run.urls_discovered == 12
        assert pipeline_run.config_snapshot == {"discovery_limit": 20}

    def test_create_queued_and_transition_to_success(
        self,
        db_session,
    ) -> None:
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="geolyse-pipeline-flow",
        )
        db_session.flush()

        assert pipeline_run.status == PipelineRunStatus.QUEUED
        assert pipeline_run.started_at is None
        assert pipeline_run.completed_at is None

        PipelineRunRepository.attach_prefect_flow_run_id(
            session=db_session,
            pipeline_run=pipeline_run,
            prefect_flow_run_id="prefect-123",
        )
        PipelineRunRepository.transition_status(
            session=db_session,
            pipeline_run=pipeline_run,
            new_status=PipelineRunStatus.RUNNING,
        )
        PipelineRunRepository.transition_status(
            session=db_session,
            pipeline_run=pipeline_run,
            new_status=PipelineRunStatus.SUCCEEDED,
        )
        db_session.flush()

        stored_run = PipelineRunRepository.find_by_id(
            session=db_session,
            entity_id=pipeline_run.id,
        )

        assert stored_run is not None
        assert stored_run.prefect_flow_run_id == "prefect-123"
        assert stored_run.status == PipelineRunStatus.SUCCEEDED
        assert stored_run.started_at is not None
        assert stored_run.completed_at is not None
        assert stored_run.completion_notification_status == CompletionNotificationStatus.PENDING

    def test_completion_notification_is_queued_once(self, db_session) -> None:
        pipeline_run = PipelineRunRepository.create_queued(db_session, "project-analysis")
        PipelineRunRepository.transition_status(
            db_session, pipeline_run, PipelineRunStatus.SUCCEEDED
        )

        PipelineRunRepository.transition_status(
            db_session, pipeline_run, PipelineRunStatus.SUCCEEDED
        )

        assert pipeline_run.completion_notification_status == CompletionNotificationStatus.PENDING
        assert pipeline_run.completion_notification_attempts == 0

    def test_expired_completion_notification_lease_can_be_reclaimed(self, db_session) -> None:
        pipeline_run = PipelineRunRepository.create_queued(db_session, "project-analysis")
        now = datetime.now(timezone.utc)
        PipelineRunRepository.transition_status(
            db_session, pipeline_run, PipelineRunStatus.SUCCEEDED, now
        )
        assert PipelineRunRepository.claim_completion_notification(
            db_session, pipeline_run, now=now
        )
        assert not PipelineRunRepository.claim_completion_notification(
            db_session, pipeline_run, now=now
        )

        assert PipelineRunRepository.claim_completion_notification(
            db_session, pipeline_run, now=now + timedelta(minutes=3)
        )
        assert pipeline_run.completion_notification_attempts == 2

    def test_terminal_status_cannot_transition(
        self,
        db_session,
    ) -> None:
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="geolyse-pipeline-flow",
        )
        PipelineRunRepository.transition_status(
            session=db_session,
            pipeline_run=pipeline_run,
            new_status=PipelineRunStatus.FAILED,
        )

        with pytest.raises(InvalidPipelineRunTransitionError):
            PipelineRunRepository.transition_status(
                session=db_session,
                pipeline_run=pipeline_run,
                new_status=PipelineRunStatus.RUNNING,
            )

    def test_record_failure_sanitizes_error_summary(
        self,
        db_session,
    ) -> None:
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="geolyse-pipeline-flow",
        )

        PipelineRunRepository.record_failure(
            session=db_session,
            pipeline_run=pipeline_run,
            error_type="  RuntimeError  ",
            error_message="Sensitive traceback line\nwith details" * 100,
        )

        assert pipeline_run.status == PipelineRunStatus.FAILED
        assert pipeline_run.error_type == "RuntimeError"
        assert pipeline_run.error_message is not None
        assert "\n" not in pipeline_run.error_message
        assert len(pipeline_run.error_message) <= 500
        assert pipeline_run.completed_at is not None
