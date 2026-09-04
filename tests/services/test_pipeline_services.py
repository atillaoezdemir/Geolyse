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
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from services.api.src.pipelines.services import (
    ActivePipelineRunConflictError,
    cancel_pipeline_run,
    trigger_pipeline_run,
)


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
        assert trigger_deployment.call_args.kwargs["idempotency_key"] == (
            f"pipeline-run:{response.id}"
        )
        assert parameters == {
            "pipeline_run_id": response.id,
            "project_id": str(project.id),
            "discovery_limit": 5,
            "worker_limit": 20,
            "ai_limit": 20,
        }
        assert "classification_limit" not in parameters

    def test_trigger_pipeline_run_uses_project_analysis_limits(self, db_session, mocker) -> None:
        project = _create_project(db_session)
        project.worker_limit = 40
        project.ai_limit = 25
        db_session.flush()
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        trigger_deployment = mocker.Mock(return_value=SimpleNamespace(id="prefect-run-id"))

        trigger_pipeline_run(
            pipeline_name="project-analysis",
            request=PipelineRunCreateRequestDto(project_id=project.id),
            trigger_deployment=trigger_deployment,
        )

        assert trigger_deployment.call_args.kwargs["parameters"]["worker_limit"] == 40
        assert trigger_deployment.call_args.kwargs["parameters"]["ai_limit"] == 25

    def test_trigger_pipeline_run_keeps_durable_pending_run_when_prefect_trigger_fails(
        self,
        db_session,
        mocker,
    ) -> None:
        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        response = trigger_pipeline_run(
            pipeline_name="geolyse-pipeline-flow",
            request=PipelineRunCreateRequestDto(project_id=project.id),
            trigger_deployment=mocker.Mock(side_effect=RuntimeError("Prefect unavailable")),
        )

        stored_runs = db_session.query(PipelineRun).all()

        assert len(stored_runs) == 1
        assert response.status == PipelineRunStatus.PENDING_SUBMISSION
        assert stored_runs[0].status == PipelineRunStatus.PENDING_SUBMISSION
        assert stored_runs[0].submission_attempts == 1
        assert stored_runs[0].next_submission_at is not None

    def test_trigger_idempotency_replays_original_without_resubmission(
        self, db_session, mocker
    ) -> None:
        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        trigger_deployment = mocker.Mock(return_value=SimpleNamespace(id=str(uuid4())))
        request = PipelineRunCreateRequestDto(project_id=project.id)

        first = trigger_pipeline_run(
            "project-analysis",
            request,
            trigger_deployment,
            idempotency_key="request-1",
        )
        replay = trigger_pipeline_run(
            "geolyse-pipeline-flow",
            request,
            trigger_deployment,
            idempotency_key="request-1",
        )

        assert replay.id == first.id
        assert replay.disposition == "replayed"
        trigger_deployment.assert_called_once()

    def test_trigger_rejects_different_request_while_active(self, db_session, mocker) -> None:
        project = _create_project(db_session)
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        trigger_deployment = mocker.Mock(return_value=SimpleNamespace(id=str(uuid4())))
        request = PipelineRunCreateRequestDto(project_id=project.id)
        trigger_pipeline_run("project-analysis", request, trigger_deployment)

        with pytest.raises(ActivePipelineRunConflictError):
            trigger_pipeline_run("geolyse-pipeline-flow", request, trigger_deployment)

    def test_cancellation_is_idempotent_after_prefect_id_assignment(
        self, db_session, mocker
    ) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            db_session, "project-analysis", project_id=project.id
        )
        pipeline_run.prefect_flow_run_id = str(uuid4())
        db_session.flush()
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        cancel_prefect = mocker.patch(
            "services.api.src.pipelines.services.request_prefect_cancellation"
        )

        first = cancel_pipeline_run(pipeline_run.id)
        replay = cancel_pipeline_run(pipeline_run.id)

        assert first.accepted is True
        assert replay.accepted is False
        assert pipeline_run.status == PipelineRunStatus.CANCELLING
        cancel_prefect.assert_called_once()

    def test_cancellation_before_submission_finishes_immediately(
        self, db_session, mocker
    ) -> None:
        project = _create_project(db_session)
        creation = PipelineRunRepository.create_pending_submission_atomic(
            db_session, "project-analysis", project.id
        )
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        cancel_prefect = mocker.patch(
            "services.api.src.pipelines.services.request_prefect_cancellation"
        )

        result = cancel_pipeline_run(creation.pipeline_run.id)

        assert result.response.status == PipelineRunStatus.CANCELLED
        cancel_prefect.assert_not_called()
