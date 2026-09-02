from uuid import uuid4

from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.tasks.schemas import PageAnalysisTriggerDto


def test_task_list_not_found(client, mocker) -> None:
    from services.api.src.tasks.services import TaskProjectNotFoundError

    mocker.patch(
        "services.api.src.tasks.router.get_project_tasks",
        side_effect=TaskProjectNotFoundError("Project not found"),
    )
    response = client.get(f"/projects/{uuid4()}/tasks")
    assert response.status_code == 404


def test_patch_recommendation_validates_payload(client) -> None:
    response = client.patch(
        f"/projects/{uuid4()}/recommendations/{uuid4()}",
        json={},
    )
    assert response.status_code == 422


def test_page_analysis_returns_accepted(client, mocker) -> None:
    run_id = uuid4()
    start = mocker.patch(
        "services.api.src.tasks.router.trigger_page_analysis",
        return_value=PageAnalysisTriggerDto(
            pipeline_run_id=run_id,
            status=PipelineRunStatus.QUEUED,
        ),
    )
    project_id = uuid4()
    page_id = uuid4()

    response = client.post(f"/projects/{project_id}/pages/{page_id}/analysis")

    assert response.status_code == 202
    assert response.json() == {
        "pipeline_run_id": str(run_id),
        "status": "QUEUED",
        "disposition": "created",
    }
    start.assert_called_once_with(project_id=project_id, page_id=page_id)


def test_page_analysis_conflict(client, mocker) -> None:
    from services.api.src.tasks.services import PageAnalysisConflictError

    mocker.patch(
        "services.api.src.tasks.router.trigger_page_analysis",
        side_effect=PageAnalysisConflictError("Page analysis is already running"),
    )
    response = client.post(f"/projects/{uuid4()}/pages/{uuid4()}/analysis")
    assert response.status_code == 409
    assert response.json()["detail"] == "Page analysis is already running"
