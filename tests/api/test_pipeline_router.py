from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.pipelines.schemas import (
    PipelineRunResponseDto,
    PipelineRunTriggerResponseDto,
)
from services.api.src.pipelines.services import (
    InvalidPipelineRequestError,
    PipelineTriggerError,
    PipelineRunMutationResult,
    PipelineRunRetryBackoffError,
    UnknownPipelineError,
)


class TestPipelineRouter:
    def test_trigger_pipeline_run_returns_accepted(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        run_id = uuid4()
        mock_trigger = mocker.patch(
            "services.api.src.pipelines.router.trigger_pipeline_run",
            return_value=PipelineRunTriggerResponseDto(
                id=str(run_id),
                pipeline="geolyse-pipeline-flow",
                status=PipelineRunStatus.QUEUED,
                prefect_flow_run_id="prefect-run-id",
            ),
        )

        response = client.post(
            "/pipelines/geolyse-pipeline-flow/runs",
            json={"project_id": "12345678-1234-5678-1234-567812345678"},
        )

        assert response.status_code == 202
        assert response.json() == {
            "id": str(run_id),
            "pipeline": "geolyse-pipeline-flow",
            "status": "QUEUED",
            "prefect_flow_run_id": "prefect-run-id",
            "project_id": None,
            "disposition": "created",
        }
        mock_trigger.assert_called_once()

    def test_trigger_pipeline_run_unknown_pipeline_returns_not_found(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mocker.patch(
            "services.api.src.pipelines.router.trigger_pipeline_run",
            side_effect=UnknownPipelineError("unknown"),
        )

        response = client.post("/pipelines/unknown/runs", json={})

        assert response.status_code == 404
        assert response.json() == {"detail": "Pipeline not found"}

    def test_project_analysis_requires_project_id(self, client: TestClient, mocker) -> None:
        mocker.patch(
            "services.api.src.pipelines.router.trigger_pipeline_run",
            side_effect=InvalidPipelineRequestError("project_id is required for project-analysis"),
        )

        response = client.post("/pipelines/project-analysis/runs", json={})

        assert response.status_code == 422
        assert response.json() == {"detail": "project_id is required for project-analysis"}

    def test_trigger_pipeline_run_prefect_failure_returns_bad_gateway(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mocker.patch(
            "services.api.src.pipelines.router.trigger_pipeline_run",
            side_effect=PipelineTriggerError("failed"),
        )

        response = client.post("/pipelines/geolyse-pipeline-flow/runs", json={})

        assert response.status_code == 502
        assert response.json() == {"detail": "Could not trigger pipeline"}

    def test_get_pipeline_run_status_returns_state(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        run_id = uuid4()
        created_at = datetime(2026, 7, 19, tzinfo=timezone.utc)
        started_at = datetime(2026, 7, 19, 0, 1, tzinfo=timezone.utc)
        mocker.patch(
            "services.api.src.pipelines.router.get_pipeline_run",
            return_value=PipelineRunResponseDto(
                id=str(run_id),
                pipeline="geolyse-pipeline-flow",
                status=PipelineRunStatus.RUNNING,
                prefect_flow_run_id="prefect-run-id",
                project_id=None,
                created_at=created_at,
                started_at=started_at,
                completed_at=None,
                error_type=None,
                error_message=None,
            ),
        )

        response = client.get(f"/pipeline-runs/{run_id}")

        assert response.status_code == 200
        assert response.json()["status"] == "RUNNING"

    def test_get_pipeline_run_status_missing_returns_not_found(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        run_id = uuid4()
        mocker.patch(
            "services.api.src.pipelines.router.get_pipeline_run",
            return_value=None,
        )

        response = client.get(f"/pipeline-runs/{run_id}")

        assert response.status_code == 404
        assert response.json() == {"detail": "Pipeline run not found"}

    def test_cancel_pipeline_run_returns_accepted(self, client: TestClient, mocker) -> None:
        run_id = uuid4()
        mocker.patch(
            "services.api.src.pipelines.router.cancel_pipeline_run",
            return_value=PipelineRunMutationResult(
                response=PipelineRunTriggerResponseDto(
                    id=str(run_id),
                    pipeline="project-analysis",
                    status=PipelineRunStatus.CANCELLING,
                    prefect_flow_run_id=str(uuid4()),
                ),
                accepted=True,
            ),
        )

        response = client.post(f"/pipeline-runs/{run_id}/cancel")

        assert response.status_code == 202
        assert response.json()["status"] == "CANCELLING"

    def test_repeated_cancel_returns_ok(self, client: TestClient, mocker) -> None:
        run_id = uuid4()
        mocker.patch(
            "services.api.src.pipelines.router.cancel_pipeline_run",
            return_value=PipelineRunMutationResult(
                response=PipelineRunTriggerResponseDto(
                    id=str(run_id),
                    pipeline="project-analysis",
                    status=PipelineRunStatus.CANCELLED,
                    prefect_flow_run_id=str(uuid4()),
                    disposition="replayed",
                ),
                accepted=False,
            ),
        )

        response = client.post(f"/pipeline-runs/{run_id}/cancel")

        assert response.status_code == 200
        assert response.json()["disposition"] == "replayed"

    def test_retry_backoff_returns_retry_after(self, client: TestClient, mocker) -> None:
        run_id = uuid4()
        mocker.patch(
            "services.api.src.pipelines.router.retry_pipeline_run",
            side_effect=PipelineRunRetryBackoffError(42),
        )

        response = client.post(f"/pipeline-runs/{run_id}/retry")

        assert response.status_code == 429
        assert response.headers["retry-after"] == "42"
