from __future__ import annotations

import pytest

import packages.core.db.models  # noqa: F401
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.pipeline_runs import (
    InvalidPipelineRunTransitionError,
    PipelineRunStatus,
    PipelineRunStageStatus,
)


class TestPipelineRunRepository:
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
