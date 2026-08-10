from __future__ import annotations

from importlib import import_module
from uuid import UUID

from fastapi import APIRouter, HTTPException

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
    summary="Fetch a site and optionally run page-level GEO evaluation",
)
async def post_fetch_site(payload: FetchSiteRequest) -> FetchSiteResponse:
    try:
        project_id, project_name, domain, website_url, sitemap_url = get_or_create_site_project(
            website_url=payload.website_url,
            name=payload.name,
            sitemap_url=payload.sitemap_url,
        )
        sitemap_flow = import_module("flows.sitemap_flow").sitemap_flow
        worker_flow = import_module("flows.worker_flow").worker_flow
        sitemap_flow(
            project_id=project_id,
            sitemap_url=payload.sitemap_url or sitemap_url or None,
            seed_url=website_url,
            max_discovered_urls=payload.discovery_limit,
            process_pdfs=False,
        )
        await worker_flow(project_id=project_id, limit=payload.worker_limit)

        ai_runs: list[dict[str, object]] = []
        if payload.run_ai:
            page_level_geo_evaluation_flow = import_module(
                "flows.llm_scoring.llm_scoring"
            ).page_level_geo_evaluation_flow
            ai_runs = await page_level_geo_evaluation_flow(
                project_id=project_id,
                limit=payload.ai_limit,
                force=payload.force_ai,
            )
        return build_fetch_site_response(
            project_id=project_id,
            project_name=project_name,
            domain=domain,
            website_url=website_url,
            discovery_limit=payload.discovery_limit,
            worker_limit=payload.worker_limit,
            ai_runs=ai_runs,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post(
    "/projects/{project_id}/runs",
    response_model=TriggerEvaluationResponse,
    summary="Run manual page-level GEO evaluation",
)
async def post_project_evaluation_run(
    project_id: str,
    payload: TriggerEvaluationRequest,
) -> TriggerEvaluationResponse:
    try:
        page_level_geo_evaluation_flow = import_module(
            "flows.llm_scoring.llm_scoring"
        ).page_level_geo_evaluation_flow
        runs = await page_level_geo_evaluation_flow(
            project_id=UUID(project_id),
            limit=payload.limit,
            force=payload.force,
            url_ids=[UUID(url_id) for url_id in payload.url_ids] if payload.url_ids else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return TriggerEvaluationResponse(project_id=project_id, count=len(runs), runs=runs)
