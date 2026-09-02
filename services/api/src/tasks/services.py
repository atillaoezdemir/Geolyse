from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, load_only

from infra.db.session import get_session
from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.RecommendationTask import (
    RecommendationPriority,
    RecommendationStatus,
    RecommendationTask,
)
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLContentSnapshotRepository import URLContentSnapshotRepository
from packages.core.pipeline_runs import ACTIVE_PIPELINE_RUN_STATUSES
from services.api.src.pipelines.schemas import (
    PipelineRunCreateRequestDto,
    PipelineRunTriggerResponseDto,
)
from services.api.src.pipelines.services import (
    PROJECT_ANALYSIS,
    create_pipeline_run_in_session,
    dispatch_pipeline_run,
)
from services.api.src.tasks.schemas import (
    PageAnalysisStatus,
    PageAnalysisTriggerDto,
    PageTaskDto,
    PageTaskFilter,
    PageTaskSort,
    PageWorkflowStatus,
    ProjectTaskListDto,
    RecommendationTaskDto,
    RecommendationTaskUpdateDto,
    TaskSummaryDto,
)


class TaskProjectNotFoundError(ValueError):
    pass


class PageNotFoundError(ValueError):
    pass


class RecommendationNotFoundError(ValueError):
    pass


class PageAnalysisConflictError(ValueError):
    pass


@dataclass(frozen=True)
class LatestEvaluation:
    evaluation: LLMPageEvaluationRun
    content_type: LLMContentType | None


PipelineTrigger = Callable[[str, PipelineRunCreateRequestDto], PipelineRunTriggerResponseDto]


def get_project_tasks(
    project_id: UUID,
    task_filter: PageTaskFilter = PageTaskFilter.ALL,
    sort: PageTaskSort = PageTaskSort.PRIORITY,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> ProjectTaskListDto:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=project_id)
        if project is None:
            raise TaskProjectNotFoundError("Project not found")

        pages = list(
            session.scalars(
                select(URL)
                .options(
                    load_only(
                        URL.id,
                        URL.url,
                        URL.status,
                        URL.last_crawled,
                        URL.updated_at,
                    )
                )
                .where(URL.project_id == project_id)
                .order_by(URL.updated_at.desc())
            ).all()
        )
        snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(
            session=session,
            url_ids=[page.id for page in pages],
        )
        latest_evaluations = _latest_evaluations(session, project_id)
        recommendations = list(
            session.scalars(
                select(RecommendationTask)
                .where(RecommendationTask.project_id == project_id)
                .where(RecommendationTask.is_current.is_(True))
            ).all()
        )
        active_page_ids = _active_analysis_page_ids(session, project_id)

        recommendations_by_page: dict[UUID, list[RecommendationTask]] = {}
        for recommendation in recommendations:
            recommendations_by_page.setdefault(recommendation.url_id, []).append(recommendation)

        page_dtos = [
            _page_to_dto(
                page=page,
                snapshot=snapshots.get(page.id),
                latest_evaluation=latest_evaluations.get(page.id),
                recommendations=recommendations_by_page.get(page.id, []),
                analysis_queued=page.id in active_page_ids,
            )
            for page in pages
        ]

    summary = _build_summary(page_dtos)
    filtered = _filter_pages(page_dtos, task_filter=task_filter, search=search)
    sorted_pages = _sort_pages(filtered, sort=sort)
    normalized_limit = max(1, min(limit, 100))
    normalized_offset = max(0, offset)
    return ProjectTaskListDto(
        project_id=project_id,
        summary=summary,
        total=len(sorted_pages),
        limit=normalized_limit,
        offset=normalized_offset,
        pages=sorted_pages[normalized_offset : normalized_offset + normalized_limit],
    )


def update_recommendation_task(
    project_id: UUID,
    recommendation_id: UUID,
    payload: RecommendationTaskUpdateDto,
) -> RecommendationTaskDto:
    with get_session() as session:
        task = session.scalar(
            select(RecommendationTask).where(
                RecommendationTask.id == recommendation_id,
                RecommendationTask.project_id == project_id,
            )
        )
        if task is None:
            raise RecommendationNotFoundError("Recommendation not found")

        now = datetime.now(timezone.utc)
        if payload.priority is not None:
            task.priority = payload.priority
        if payload.status is not None:
            task.status = payload.status
            if payload.status == RecommendationStatus.DONE:
                task.completed_at = now
                task.dismissed_at = None
                task.dismissal_reason = None
            elif payload.status == RecommendationStatus.DISMISSED:
                task.dismissed_at = now
                task.completed_at = None
                task.dismissal_reason = (payload.dismissal_reason or "").strip() or None
            else:
                task.completed_at = None
                task.dismissed_at = None
                task.dismissal_reason = None
        session.flush()
        return _recommendation_to_dto(task)


def trigger_page_analysis(
    project_id: UUID,
    page_id: UUID,
    trigger: PipelineTrigger | None = None,
    *,
    idempotency_key: str | None = None,
) -> PageAnalysisTriggerDto:
    request = PipelineRunCreateRequestDto(
        project_id=project_id,
        run_ai=True,
        force_ai=True,
        process_pdfs=False,
        llm_only=True,
        url_ids=[page_id],
        ai_limit=1,
    )
    with get_session() as session:
        page = session.scalar(
            select(URL).where(URL.id == page_id, URL.project_id == project_id)
        )
        if page is None:
            raise PageNotFoundError("Page not found")
        snapshot = URLContentSnapshotRepository.find_latest_by_url_id(
            session=session,
            url_id=page.id,
        )
        if (
            page.status != URLStatus.DONE
            or snapshot is None
            or not (snapshot.text_content or "").strip()
        ):
            raise PageAnalysisConflictError("Page must be fetched successfully before analysis")
        if trigger is None:
            creation = create_pipeline_run_in_session(
                session=session,
                pipeline=PROJECT_ANALYSIS,
                request=request,
                idempotency_key=idempotency_key,
            )
            if not creation.created and not creation.replayed:
                raise PageAnalysisConflictError("Project analysis is already running")
            pipeline_run_id = creation.pipeline_run.id
            created = creation.created
        else:
            pipeline_run_id = None
            created = False

    if trigger is not None:
        response = trigger("project-analysis", request)
        return PageAnalysisTriggerDto(
            pipeline_run_id=UUID(response.id),
            status=response.status,
            disposition=response.disposition,
        )

    if pipeline_run_id is None:
        raise RuntimeError("Pipeline run ID was not created")
    if created:
        dispatch_pipeline_run(pipeline_run_id)
    with get_session() as session:
        stored_run = session.get(PipelineRun, pipeline_run_id)
        if stored_run is None:
            raise RuntimeError(f"Pipeline run not found after creation: {pipeline_run_id}")
        return PageAnalysisTriggerDto(
            pipeline_run_id=stored_run.id,
            status=stored_run.status,
            disposition="created" if created else "replayed",
        )


def _latest_evaluations(
    session: Session,
    project_id: UUID,
) -> dict[UUID, LatestEvaluation]:
    rows = session.execute(
        select(LLMPageEvaluationRun, LLMContentType)
        .options(
            load_only(
                LLMPageEvaluationRun.id,
                LLMPageEvaluationRun.url_id,
                LLMPageEvaluationRun.status,
                LLMPageEvaluationRun.content_type_id,
                LLMPageEvaluationRun.error_message,
                LLMPageEvaluationRun.started_at,
                LLMPageEvaluationRun.finished_at,
                LLMPageEvaluationRun.created_at,
            )
        )
        .outerjoin(LLMContentType, LLMContentType.id == LLMPageEvaluationRun.content_type_id)
        .where(LLMPageEvaluationRun.project_id == project_id)
        .order_by(
            LLMPageEvaluationRun.url_id,
            LLMPageEvaluationRun.started_at.desc(),
            LLMPageEvaluationRun.created_at.desc(),
        )
    ).all()
    result: dict[UUID, LatestEvaluation] = {}
    for evaluation, content_type in rows:
        result.setdefault(
            evaluation.url_id,
            LatestEvaluation(evaluation=evaluation, content_type=content_type),
        )
    return result


def _active_analysis_page_ids(session: Session, project_id: UUID) -> set[UUID]:
    runs = list(
        session.scalars(
            select(PipelineRun)
            .where(PipelineRun.project_id == project_id)
            .where(PipelineRun.status.in_(ACTIVE_PIPELINE_RUN_STATUSES))
        ).all()
    )
    result: set[UUID] = set()
    for run in runs:
        for raw_id in run.config_snapshot.get("url_ids", []):
            try:
                result.add(UUID(str(raw_id)))
            except ValueError:
                continue
    return result


def _page_analysis_active(session: Session, project_id: UUID, page_id: UUID) -> bool:
    evaluation_status = session.scalar(
        select(LLMPageEvaluationRun.status)
        .where(
            LLMPageEvaluationRun.project_id == project_id,
            LLMPageEvaluationRun.url_id == page_id,
        )
        .order_by(LLMPageEvaluationRun.started_at.desc())
        .limit(1)
    )
    return evaluation_status in {"queued", "running"} or page_id in _active_analysis_page_ids(
        session, project_id
    )


def _page_to_dto(
    page: URL,
    snapshot: URLContentSnapshot | None,
    latest_evaluation: LatestEvaluation | None,
    recommendations: list[RecommendationTask],
    analysis_queued: bool,
) -> PageTaskDto:
    analysis_status = _analysis_status(latest_evaluation, analysis_queued)
    task_dtos = [_recommendation_to_dto(task) for task in recommendations]
    workflow_status = _workflow_status(analysis_status, task_dtos)
    open_tasks = [task for task in task_dtos if task.status == RecommendationStatus.OPEN]
    return PageTaskDto(
        page_id=page.id,
        title=(snapshot.h1 or snapshot.title) if snapshot else None,
        url=page.url,
        crawl_status=getattr(page.status, "value", str(page.status)),
        analysis_status=analysis_status,
        workflow_status=workflow_status,
        content_type=(
            latest_evaluation.content_type.name
            if latest_evaluation and latest_evaluation.content_type
            else None
        ),
        recommendation_count=len(task_dtos),
        open_recommendation_count=len(open_tasks),
        done_recommendation_count=sum(
            task.status == RecommendationStatus.DONE for task in task_dtos
        ),
        dismissed_recommendation_count=sum(
            task.status == RecommendationStatus.DISMISSED for task in task_dtos
        ),
        highest_priority=_highest_priority(open_tasks),
        last_analyzed_at=(latest_evaluation.evaluation.finished_at if latest_evaluation else None),
        last_crawled_at=page.last_crawled,
        analysis_error=(latest_evaluation.evaluation.error_message if latest_evaluation else None),
        recommendations=task_dtos,
    )


def _recommendation_to_dto(task: RecommendationTask) -> RecommendationTaskDto:
    return RecommendationTaskDto(
        id=task.id,
        page_id=task.url_id,
        evaluation_run_id=task.evaluation_run_id,
        description=task.description,
        reason=task.reason,
        category=task.category,
        priority=task.priority,
        status=task.status,
        completed_at=task.completed_at,
        dismissed_at=task.dismissed_at,
        dismissal_reason=task.dismissal_reason,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


def _analysis_status(
    latest: LatestEvaluation | None,
    analysis_queued: bool,
) -> PageAnalysisStatus:
    if analysis_queued:
        return PageAnalysisStatus.QUEUED
    if latest is None:
        return PageAnalysisStatus.NOT_ANALYZED
    if latest.evaluation.status in {"queued", "running"}:
        return PageAnalysisStatus.ANALYZING
    if latest.evaluation.status in {"completed", "partial"}:
        return PageAnalysisStatus.COMPLETED
    return PageAnalysisStatus.FAILED


def _workflow_status(
    analysis_status: PageAnalysisStatus,
    recommendations: list[RecommendationTaskDto],
) -> PageWorkflowStatus:
    if analysis_status == PageAnalysisStatus.NOT_ANALYZED:
        return PageWorkflowStatus.NOT_ANALYZED
    if analysis_status in {PageAnalysisStatus.QUEUED, PageAnalysisStatus.ANALYZING}:
        return PageWorkflowStatus.ANALYZING
    if analysis_status == PageAnalysisStatus.FAILED:
        return PageWorkflowStatus.FAILED
    if any(task.status == RecommendationStatus.OPEN for task in recommendations):
        return PageWorkflowStatus.NEEDS_ATTENTION
    if recommendations and all(
        task.status == RecommendationStatus.DISMISSED for task in recommendations
    ):
        return PageWorkflowStatus.DISMISSED
    return PageWorkflowStatus.COMPLETED


def _highest_priority(
    recommendations: list[RecommendationTaskDto],
) -> RecommendationPriority | None:
    if not recommendations:
        return None
    rank = {
        RecommendationPriority.LOW: 1,
        RecommendationPriority.MEDIUM: 2,
        RecommendationPriority.HIGH: 3,
    }
    return max(
        (task.priority for task in recommendations),
        key=lambda priority: rank[priority],
    )


def _build_summary(pages: list[PageTaskDto]) -> TaskSummaryDto:
    recommendations = [task for page in pages for task in page.recommendations]
    return TaskSummaryDto(
        total_pages=len(pages),
        pages_requiring_action=sum(
            page.workflow_status == PageWorkflowStatus.NEEDS_ATTENTION for page in pages
        ),
        open_recommendations=sum(
            task.status == RecommendationStatus.OPEN for task in recommendations
        ),
        high_priority_recommendations=sum(
            task.status == RecommendationStatus.OPEN
            and task.priority == RecommendationPriority.HIGH
            for task in recommendations
        ),
        completed_recommendations=sum(
            task.status == RecommendationStatus.DONE for task in recommendations
        ),
        dismissed_recommendations=sum(
            task.status == RecommendationStatus.DISMISSED for task in recommendations
        ),
    )


def _filter_pages(
    pages: list[PageTaskDto],
    task_filter: PageTaskFilter,
    search: str | None,
) -> list[PageTaskDto]:
    normalized_search = (search or "").strip().casefold()
    result = pages
    if task_filter != PageTaskFilter.ALL:
        expected = PageWorkflowStatus(task_filter.value)
        result = [page for page in result if page.workflow_status == expected]
    if normalized_search:
        result = [
            page
            for page in result
            if normalized_search in (page.title or "").casefold()
            or normalized_search in page.url.casefold()
        ]
    return result


def _sort_pages(pages: list[PageTaskDto], sort: PageTaskSort) -> list[PageTaskDto]:
    priority_rank = {
        None: 0,
        RecommendationPriority.LOW: 1,
        RecommendationPriority.MEDIUM: 2,
        RecommendationPriority.HIGH: 3,
    }
    if sort == PageTaskSort.TITLE:
        return sorted(pages, key=lambda page: (page.title or page.url).casefold())
    if sort == PageTaskSort.RECOMMENDATIONS:
        return sorted(pages, key=lambda page: page.open_recommendation_count, reverse=True)
    if sort == PageTaskSort.NEWEST_ANALYSIS:
        return sorted(
            pages, key=lambda page: _datetime_sort_value(page.last_analyzed_at), reverse=True
        )
    if sort == PageTaskSort.OLDEST_UNRESOLVED:
        return sorted(pages, key=lambda page: _datetime_sort_value(page.last_analyzed_at))
    return sorted(
        pages,
        key=lambda page: (
            priority_rank[page.highest_priority],
            page.open_recommendation_count,
        ),
        reverse=True,
    )


def _datetime_sort_value(value: datetime | None) -> float:
    return value.timestamp() if value is not None else 0.0
