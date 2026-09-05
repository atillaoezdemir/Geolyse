from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from packages.core.db.models.AdminUser import AdminUser
from services.api.src.auth.dependencies import get_current_admin

from services.api.src.pipelines.schemas import (
    PipelineRunCreateRequestDto,
    PipelineRunResponseDto,
    PipelineRunTriggerResponseDto,
)
from services.api.src.pipelines.services import (
    ActivePipelineRunConflictError,
    InvalidPipelineRequestError,
    PipelineRunNotFoundError,
    PipelineRunOperationConflictError,
    PipelineRunRetryBackoffError,
    PipelineTriggerError,
    UnknownPipelineError,
    cancel_pipeline_run,
    get_pipeline_run,
    get_project_pipeline_runs,
    retry_pipeline_run,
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
    response: Response,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    current_admin: AdminUser = Depends(get_current_admin),
) -> PipelineRunTriggerResponseDto:
    try:
        if idempotency_key is None:
            result = trigger_pipeline_run(
                pipeline_name=pipeline_name, request=payload, triggered_by_user_id=current_admin.id
            )
        else:
            result = trigger_pipeline_run(
                pipeline_name=pipeline_name,
                request=payload,
                idempotency_key=idempotency_key,
                triggered_by_user_id=current_admin.id,
            )
        if result.disposition == "replayed":
            response.status_code = status.HTTP_200_OK
        return result
    except UnknownPipelineError as exc:
        raise HTTPException(status_code=404, detail="Pipeline not found") from exc
    except InvalidPipelineRequestError as exc:
        status_code = 404 if str(exc) == "Project not found" else 422
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc
    except PipelineTriggerError as exc:
        raise HTTPException(status_code=502, detail="Could not trigger pipeline") from exc
    except ActivePipelineRunConflictError as exc:
        active = PipelineRunTriggerResponseDto.from_model(exc.pipeline_run)
        raise HTTPException(
            status_code=409,
            detail={
                "code": "active_pipeline_run_exists",
                "message": str(exc),
                "active_run": active.dict(),
            },
        ) from exc


@router.post(
    "/pipeline-runs/{run_id}/cancel",
    response_model=PipelineRunTriggerResponseDto,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Cancel a pipeline run",
)
def post_pipeline_run_cancel(run_id: UUID, response: Response) -> PipelineRunTriggerResponseDto:
    try:
        result = cancel_pipeline_run(run_id)
    except PipelineRunNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Pipeline run not found") from exc
    except PipelineRunOperationConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": exc.code, "message": str(exc)},
        ) from exc
    if not result.accepted:
        response.status_code = status.HTTP_200_OK
    return result.response


@router.post(
    "/pipeline-runs/{run_id}/retry",
    response_model=PipelineRunTriggerResponseDto,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Retry a failed pipeline run",
)
def post_pipeline_run_retry(run_id: UUID, response: Response) -> PipelineRunTriggerResponseDto:
    try:
        result = retry_pipeline_run(run_id)
    except PipelineRunNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Pipeline run not found") from exc
    except PipelineRunRetryBackoffError as exc:
        raise HTTPException(
            status_code=429,
            detail={"code": "pipeline_run_retry_backoff", "message": str(exc)},
            headers={"Retry-After": str(exc.retry_after_seconds)},
        ) from exc
    except ActivePipelineRunConflictError as exc:
        active = PipelineRunTriggerResponseDto.from_model(exc.pipeline_run)
        raise HTTPException(
            status_code=409,
            detail={
                "code": "active_pipeline_run_exists",
                "message": str(exc),
                "active_run": active.dict(),
            },
        ) from exc
    except PipelineRunOperationConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": exc.code, "message": str(exc)},
        ) from exc
    if not result.accepted:
        response.status_code = status.HTTP_200_OK
    return result.response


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
