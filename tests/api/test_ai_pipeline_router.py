from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.pipelines.schemas import PipelineRunTriggerResponseDto


def test_site_fetch_is_thin_async_pipeline_wrapper(
    client: TestClient,
    mocker,
) -> None:
    project_id = uuid4()
    pipeline_run_id = uuid4()
    mocker.patch(
        "services.api.src.ai_pipeline.router.get_or_create_site_project",
        return_value=(
            project_id,
            "Example",
            "example.com",
            "https://example.com",
            "https://example.com/sitemap.xml",
        ),
    )
    trigger = mocker.patch(
        "services.api.src.ai_pipeline.router.trigger_pipeline_run",
        return_value=PipelineRunTriggerResponseDto(
            id=str(pipeline_run_id),
            pipeline="project-analysis",
            status=PipelineRunStatus.QUEUED,
            prefect_flow_run_id="prefect-run-id",
        ),
    )

    response = client.post(
        "/admin/ai-pipeline/sites/fetch",
        json={"website_url": "https://example.com", "run_ai": True},
    )

    assert response.status_code == 202
    assert response.json()["pipeline_run_id"] == str(pipeline_run_id)
    assert response.json()["status"] == "QUEUED"
    request = trigger.call_args.kwargs["request"]
    assert request.project_id == project_id
    assert request.process_pdfs is True
    assert request.run_ai is True


def test_manual_evaluation_triggers_llm_only_pipeline(
    client: TestClient,
    mocker,
) -> None:
    project_id = uuid4()
    pipeline_run_id = uuid4()
    trigger = mocker.patch(
        "services.api.src.ai_pipeline.router.trigger_pipeline_run",
        return_value=PipelineRunTriggerResponseDto(
            id=str(pipeline_run_id),
            pipeline="project-analysis",
            status=PipelineRunStatus.QUEUED,
            prefect_flow_run_id="prefect-run-id",
        ),
    )

    response = client.post(
        f"/admin/ai-pipeline/projects/{project_id}/runs",
        json={"limit": 5, "force": False},
    )

    assert response.status_code == 202
    assert response.json()["pipeline_run_id"] == str(pipeline_run_id)
    request = trigger.call_args.kwargs["request"]
    assert request.llm_only is True
    assert request.ai_limit == 5
