from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query, Response, status

from services.api.src.pipelines.services import InvalidPipelineRequestError, PipelineTriggerError
from services.api.src.tasks.schemas import (
    PageAnalysisTriggerDto,
    PageTaskFilter,
    PageTaskSort,
    ProjectTaskListDto,
    RecommendationTaskDto,
    RecommendationTaskUpdateDto,
)
from services.api.src.tasks.services import (
    PageAnalysisConflictError,
    PageNotFoundError,
    RecommendationNotFoundError,
    TaskProjectNotFoundError,
    get_project_tasks,
    trigger_page_analysis,
    update_recommendation_task,
)

router = APIRouter(prefix="/projects", tags=["Recommendation Tasks"])


@router.get("/{project_id}/tasks", response_model=ProjectTaskListDto)
def list_project_tasks(
    project_id: UUID,
    task_filter: PageTaskFilter = Query(PageTaskFilter.ALL, alias="status"),
    sort: PageTaskSort = PageTaskSort.PRIORITY,
    search: str | None = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> ProjectTaskListDto:
    try:
        return get_project_tasks(
            project_id=project_id,
            task_filter=task_filter,
            sort=sort,
            search=search,
            limit=limit,
            offset=offset,
        )
    except TaskProjectNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch(
    "/{project_id}/recommendations/{recommendation_id}",
    response_model=RecommendationTaskDto,
)
def patch_recommendation(
    project_id: UUID,
    recommendation_id: UUID,
    payload: RecommendationTaskUpdateDto,
) -> RecommendationTaskDto:
    try:
        return update_recommendation_task(project_id, recommendation_id, payload)
    except RecommendationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/{project_id}/pages/{page_id}/analysis",
    response_model=PageAnalysisTriggerDto,
    status_code=status.HTTP_202_ACCEPTED,
)
def post_page_analysis(
    project_id: UUID,
    page_id: UUID,
    response: Response,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> PageAnalysisTriggerDto:
    try:
        if idempotency_key is None:
            result = trigger_page_analysis(project_id=project_id, page_id=page_id)
        else:
            result = trigger_page_analysis(
                project_id=project_id,
                page_id=page_id,
                idempotency_key=idempotency_key,
            )
        if result.disposition == "replayed":
            response.status_code = status.HTTP_200_OK
        return result
    except PageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PageAnalysisConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except PipelineTriggerError as exc:
        raise HTTPException(status_code=502, detail="Could not trigger page analysis") from exc
    except InvalidPipelineRequestError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
