from __future__ import annotations

from contextlib import contextmanager
from types import SimpleNamespace
from uuid import uuid4

import pytest

import packages.core.db.models  # noqa: F401
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.Project import Project
from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.pipelines.schemas import PipelineRunCreateRequestDto
from services.api.src.pipelines.services import PipelineTriggerError, trigger_pipeline_run


@contextmanager
def _session_context(session):
    try:
        yield session
        session.flush()
    except Exception:
        session.rollback()
        raise


def _create_project(session) -> Project:
    domain = f"{uuid4()}.example.com"
    project = Project(
        name="Example University",
        domain=domain,
        base_url=f"https://{domain}",
        website_url=f"https://{domain}",
        sitemap_url="",
        keywords=[],
        data_sources=[],
        allowed_hosts=[domain],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    session.add(project)
    session.flush()
    return project


class TestPipelineServices:
    def test_trigger_pipeline_run_creates_queued_run_and_attaches_prefect_id(
        self,
        db_session,
        mocker,
    ) -> None:
        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        trigger_deployment = mocker.Mock(return_value=SimpleNamespace(id="prefect-run-id"))

        response = trigger_pipeline_run(
            pipeline_name="geolyse-pipeline-flow",
            request=PipelineRunCreateRequestDto(
                project_id=project.id,
                discovery_limit=5,
            ),
            trigger_deployment=trigger_deployment,
        )

        assert response.status == PipelineRunStatus.QUEUED
        assert response.prefect_flow_run_id == "prefect-run-id"
        trigger_deployment.assert_called_once()
        assert trigger_deployment.call_args.kwargs["timeout"] == 0
        assert trigger_deployment.call_args.kwargs["as_subflow"] is False
        parameters = trigger_deployment.call_args.kwargs["parameters"]
        assert parameters == {
            "pipeline_run_id": response.id,
            "project_id": str(project.id),
            "discovery_limit": 5,
        }
        assert "classification_limit" not in parameters

    def test_trigger_pipeline_run_marks_run_failed_when_prefect_trigger_fails(
        self,
        db_session,
        mocker,
    ) -> None:
        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        with pytest.raises(PipelineTriggerError):
            trigger_pipeline_run(
                pipeline_name="geolyse-pipeline-flow",
                request=PipelineRunCreateRequestDto(project_id=project.id),
                trigger_deployment=mocker.Mock(side_effect=RuntimeError("Prefect unavailable")),
            )

        stored_runs = db_session.query(PipelineRun).all()

        assert len(stored_runs) == 1
        assert stored_runs[0].status == PipelineRunStatus.FAILED
        assert stored_runs[0].error_type == "RuntimeError"
        assert stored_runs[0].error_message == "Prefect unavailable"

    def test_cancel_pipeline_run_transitions_status_and_skips_active_stages(
        self,
        db_session,
        mocker,
    ) -> None:
        from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
        from packages.core.pipeline_runs import PipelineRunStageStatus
        from services.api.src.pipelines.services import cancel_pipeline_run

        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        PipelineRunRepository.transition_status(db_session, pipeline_run, PipelineRunStatus.RUNNING)
        PipelineRunRepository.start_stage(db_session, pipeline_run, "html_crawl")

        response = cancel_pipeline_run(pipeline_run.id)

        assert response.status == PipelineRunStatus.CANCELLED
        assert response.completed_at is not None
        assert len(response.stages) == 1
        assert response.stages[0].status == PipelineRunStageStatus.SKIPPED

    def test_sync_pipeline_run_from_prefect_detects_cancelled_flow(
        self,
        db_session,
        mocker,
    ) -> None:
        from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
        from services.api.src.pipelines.services import get_pipeline_run

        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        PipelineRunRepository.attach_prefect_flow_run_id(db_session, pipeline_run, "test-prefect-flow-id")
        PipelineRunRepository.transition_status(db_session, pipeline_run, PipelineRunStatus.RUNNING)
        db_session.flush()

        # Mock httpx response to return CANCELLED state from Prefect
        mock_response = mocker.Mock(
            status_code=200,
            json=lambda: {
                "state": {
                    "type": "CANCELLED",
                    "name": "Cancelled",
                    "message": "Flow cancelled in Prefect",
                }
            },
        )
        mocker.patch("httpx.Client.get", return_value=mock_response)

        response = get_pipeline_run(pipeline_run.id)

        assert response is not None
        assert response.status == PipelineRunStatus.CANCELLED

    def test_sync_pipeline_run_from_prefect_handles_404_not_found_as_cancelled(
        self,
        db_session,
        mocker,
    ) -> None:
        from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
        from services.api.src.pipelines.services import get_pipeline_run

        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        PipelineRunRepository.attach_prefect_flow_run_id(db_session, pipeline_run, "orphaned-flow-id")
        PipelineRunRepository.transition_status(db_session, pipeline_run, PipelineRunStatus.RUNNING)
        db_session.flush()

        # Mock httpx response to return 404 (flow no longer exists in orchestrator)
        mock_response = mocker.Mock(
            status_code=404,
            json=lambda: {"detail": "Flow run not found"},
        )
        mocker.patch("httpx.Client.get", return_value=mock_response)

        response = get_pipeline_run(pipeline_run.id)

        assert response is not None
        assert response.status == PipelineRunStatus.CANCELLED
