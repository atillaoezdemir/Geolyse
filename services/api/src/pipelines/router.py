from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from services.api.src.pipelines.schemas import (
    PipelineRunCreateRequestDto,
    PipelineRunResponseDto,
    PipelineRunTriggerResponseDto,
)
from services.api.src.pipelines.services import (
    PipelineTriggerError,
    UnknownPipelineError,
    get_pipeline_run,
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
