from __future__ import annotations

from contextlib import contextmanager
from types import SimpleNamespace

import pytest

import packages.core.db.models  # noqa: F401
from packages.core.db.models.PipelineRun import PipelineRun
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


class TestPipelineServices:
    def test_trigger_pipeline_run_creates_queued_run_and_attaches_prefect_id(
        self,
        db_session,
        mocker,
    ) -> None:
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        trigger_deployment = mocker.Mock(return_value=SimpleNamespace(id="prefect-run-id"))

        response = trigger_pipeline_run(
            pipeline_name="geolyse-pipeline-flow",
            request=PipelineRunCreateRequestDto(
                project_id=None,
                discovery_limit=5,
            ),
            trigger_deployment=trigger_deployment,
        )

        assert response.status == PipelineRunStatus.QUEUED
        assert response.prefect_flow_run_id == "prefect-run-id"
        trigger_deployment.assert_called_once()
        assert trigger_deployment.call_args.kwargs["timeout"] == 0
        assert trigger_deployment.call_args.kwargs["as_subflow"] is False
        assert trigger_deployment.call_args.kwargs["parameters"] == {
            "pipeline_run_id": response.id,
            "discovery_limit": 5,
        }

    def test_trigger_pipeline_run_marks_run_failed_when_prefect_trigger_fails(
        self,
        db_session,
        mocker,
    ) -> None:
        mocker.patch(
            "services.api.src.pipelines.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        with pytest.raises(PipelineTriggerError):
            trigger_pipeline_run(
                pipeline_name="geolyse-pipeline-flow",
                request=PipelineRunCreateRequestDto(),
                trigger_deployment=mocker.Mock(side_effect=RuntimeError("Prefect unavailable")),
            )

        stored_runs = db_session.query(PipelineRun).all()

        assert len(stored_runs) == 1
        assert stored_runs[0].status == PipelineRunStatus.FAILED
        assert stored_runs[0].error_type == "RuntimeError"
        assert stored_runs[0].error_message == "Prefect unavailable"
