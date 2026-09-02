from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from services.api.src.ai_pipeline.schemas import (
    AdminContentTypeDto,
    AdminPipelineConfigDto,
    AdminStepDto,
    FetchSiteRequest,
    FetchSiteResponse,
    TriggerEvaluationRequest,
    TriggerEvaluationResponse,
    UpdateContentTypeCriteriaRequest,
    UpdateStepPromptRequest,
)
from services.api.src.ai_pipeline.services import (
    build_fetch_site_response,
    get_admin_pipeline_config,
    get_or_create_site_project,
    update_content_type_criteria,
    update_step_prompt,
)
from services.api.src.pipelines.schemas import PipelineRunCreateRequestDto
from services.api.src.pipelines.services import (
    ActivePipelineRunConflictError,
    PipelineTriggerError,
    trigger_pipeline_run,
)


router = APIRouter(prefix="/admin/ai-pipeline", tags=["AI Pipeline Admin"])


@router.get(
    "/config",
    response_model=AdminPipelineConfigDto,
    summary="Get editable AI pipeline config",
)
def get_pipeline_config() -> AdminPipelineConfigDto:
    return get_admin_pipeline_config()


@router.patch(
    "/steps/{step_id}",
    response_model=AdminStepDto,
    summary="Update an AI pipeline step prompt",
)
def patch_step_prompt(
    step_id: str,
    payload: UpdateStepPromptRequest,
) -> AdminStepDto:
    step = update_step_prompt(
        step_id=step_id,
        prompt_template=payload.prompt_template,
        is_active=payload.is_active,
    )
    if step is None:
        raise HTTPException(status_code=404, detail="Step not found")
    return step


@router.put(
    "/content-types/{content_type_id}/criteria",
    response_model=AdminContentTypeDto,
    summary="Update enabled criteria for a content type",
)
def put_content_type_criteria(
    content_type_id: str,
    payload: UpdateContentTypeCriteriaRequest,
) -> AdminContentTypeDto:
    content_type = update_content_type_criteria(
        content_type_id=content_type_id,
        enabled_criteria=payload.enabled_criteria,
    )
    if content_type is None:
        raise HTTPException(status_code=404, detail="Content type not found")
    return content_type


@router.post(
    "/sites/fetch",
    response_model=FetchSiteResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Fetch a site and optionally run page-level GEO evaluation",
)
def post_fetch_site(payload: FetchSiteRequest) -> FetchSiteResponse:
    try:
        project_id, project_name, domain, website_url, _ = get_or_create_site_project(
            website_url=payload.website_url,
            name=payload.name,
            sitemap_url=payload.sitemap_url,
        )
        pipeline_run = trigger_pipeline_run(
            pipeline_name="project-analysis",
            request=PipelineRunCreateRequestDto(
                project_id=project_id,
                discovery_limit=payload.discovery_limit,
                worker_limit=payload.worker_limit,
                ai_limit=payload.ai_limit,
                run_ai=payload.run_ai,
                force_ai=payload.force_ai,
                process_pdfs=True,
            ),
        )
        return build_fetch_site_response(
            project_id=project_id,
            project_name=project_name,
            domain=domain,
            website_url=website_url,
            discovery_limit=payload.discovery_limit,
            worker_limit=payload.worker_limit,
            ai_runs=[],
            pipeline_run_id=pipeline_run.id,
            status=pipeline_run.status.value,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except PipelineTriggerError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ActivePipelineRunConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "active_pipeline_run_exists",
                "active_run_id": str(exc.pipeline_run.id),
            },
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post(
    "/projects/{project_id}/runs",
    response_model=TriggerEvaluationResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Run manual page-level GEO evaluation",
)
def post_project_evaluation_run(
    project_id: str,
    payload: TriggerEvaluationRequest,
) -> TriggerEvaluationResponse:
    try:
        pipeline_run = trigger_pipeline_run(
            pipeline_name="project-analysis",
            request=PipelineRunCreateRequestDto(
                project_id=UUID(project_id),
                discovery_limit=1,
                worker_limit=1,
                ai_limit=payload.limit,
                run_ai=True,
                force_ai=payload.force,
                process_pdfs=False,
                llm_only=True,
                url_ids=[UUID(url_id) for url_id in payload.url_ids] if payload.url_ids else None,
            ),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ActivePipelineRunConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "active_pipeline_run_exists",
                "active_run_id": str(exc.pipeline_run.id),
            },
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return TriggerEvaluationResponse(
        project_id=project_id,
        count=0,
        runs=[],
        pipeline_run_id=pipeline_run.id,
        status=pipeline_run.status.value,
    )
