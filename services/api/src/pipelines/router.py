from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from services.api.src.pipelines.schemas import (
    PipelineRunCreateRequestDto,
    PipelineRunResponseDto,
    PipelineRunTriggerResponseDto,
)
from services.api.src.pipelines.services import (
    InvalidPipelineRequestError,
    PipelineRunNotFoundError,
    PipelineRunTerminalError,
    PipelineTriggerError,
    UnknownPipelineError,
    cancel_pipeline_run,
    get_pipeline_run,
    get_project_pipeline_runs,
    trigger_pipeline_run,
)

router = APIRouter(tags=["Pipeline Runs"])


@router.post(
    "/pipelines/{pipeline_name}/runs",
    response_model=PipelineRunTriggerResponseDto,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger a pipeline run",
)
def post_pipeline_run(
    pipeline_name: str,
    payload: PipelineRunCreateRequestDto,
) -> PipelineRunTriggerResponseDto:
    try:
        return trigger_pipeline_run(
            pipeline_name=pipeline_name,
            request=payload,
        )
    except UnknownPipelineError as exc:
        raise HTTPException(status_code=404, detail="Pipeline not found") from exc
    except InvalidPipelineRequestError as exc:
        status_code = 404 if str(exc) == "Project not found" else 422
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc
    except PipelineTriggerError as exc:
        raise HTTPException(status_code=502, detail="Could not trigger pipeline") from exc


@router.get(
    "/pipeline-runs/{run_id}",
    response_model=PipelineRunResponseDto,
    summary="Get pipeline run status",
)
def get_pipeline_run_status(run_id: UUID) -> PipelineRunResponseDto:
    response = get_pipeline_run(run_id=run_id)

    if response is None:
        raise HTTPException(status_code=404, detail="Pipeline run not found")

    return response


@router.post(
    "/pipeline-runs/{run_id}/cancel",
    response_model=PipelineRunResponseDto,
    summary="Cancel an active pipeline run",
)
def post_cancel_pipeline_run(run_id: UUID) -> PipelineRunResponseDto:
    try:
        return cancel_pipeline_run(run_id=run_id)
    except PipelineRunNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PipelineRunTerminalError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to cancel pipeline run: {exc}",
        ) from exc


@router.get(
    "/projects/{project_id}/pipeline-runs",
    response_model=list[PipelineRunResponseDto],
    summary="List recent project pipeline runs",
)
def list_project_pipeline_runs(
    project_id: UUID,
    limit: int = Query(20, ge=1, le=100),
) -> list[PipelineRunResponseDto]:
    return get_project_pipeline_runs(project_id=project_id, limit=limit)
