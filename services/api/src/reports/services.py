from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from infra.db.session import get_session
from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun
from packages.core.db.models.Project import Project
from packages.core.db.models.URL import URL
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.llm_pipeline.score_contract import AGGREGATION_METHOD, SCORE_CONTRACT_VERSION
from services.api.src.reports.schemas import (
    ReportCriterionDetailDto,
    ReportPageDetailDto,
    ReportPageListDto,
    ReportPageRowDto,
    ReportProjectDto,
    ReportStatusCountsDto,
    ReportStepDetailDto,
    ScoreStatus,
)


@dataclass(frozen=True)
class LatestEvaluation:
    evaluation: LLMPageEvaluationRun
    content_type: LLMContentType | None


def get_project_report_pages(
    project_id: str,
    search: str | None = None,
    status: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> ReportPageListDto | None:
    resolved_project_id = UUID(project_id)
    normalized_limit = max(1, min(limit, 100))
    normalized_offset = max(0, offset)

    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=resolved_project_id)
        if project is None:
            return None

        total_pages = _count_pages(
            session=session,
            project_id=resolved_project_id,
            search=search,
            status=status,
        )
        status_counts = _build_status_counts(session=session, project_id=resolved_project_id)
        scored_pages = session.scalar(_scored_pages_stmt(project_id=resolved_project_id)) or 0

        pages = _find_pages(
            session=session,
            project_id=resolved_project_id,
            search=search,
            status=status,
            limit=normalized_limit,
            offset=normalized_offset,
        )
        latest_evaluations = _find_latest_evaluations(
            session=session,
            project_id=resolved_project_id,
            url_ids=[page.id for page in pages],
        )

        return ReportPageListDto(
            score_contract_version=SCORE_CONTRACT_VERSION,
            aggregation_method=AGGREGATION_METHOD,
            project=_project_to_dto(project),
            status_counts=ReportStatusCountsDto(
                total=status_counts["total"],
                pending=status_counts["pending"],
                processing=status_counts["processing"],
                done=status_counts["done"],
                failed=status_counts["failed"],
                scored=scored_pages,
            ),
            project_score=None,
            project_stars=None,
            aggregate_score=None,
            scored_pages=scored_pages,
            total_pages=total_pages,
            limit=normalized_limit,
            offset=normalized_offset,
            pages=[
                _page_to_row_dto(
                    page=page,
                    latest_evaluation=latest_evaluations.get(page.id),
                )
                for page in pages
            ],
        )


def get_project_report_page_detail(
    project_id: str,
    page_id: str,
) -> ReportPageDetailDto | None:
    resolved_project_id = UUID(project_id)
    resolved_page_id = UUID(page_id)

    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=resolved_project_id)
        if project is None:
            return None

        page = session.scalar(
            select(URL)
            .where(URL.project_id == resolved_project_id)
            .where(URL.id == resolved_page_id)
            .limit(1)
        )
        if page is None:
            return None

        latest_evaluation = _find_latest_evaluations(
            session=session,
            project_id=resolved_project_id,
            url_ids=[page.id],
        ).get(page.id)
        row = _page_to_row_dto(page=page, latest_evaluation=latest_evaluation)

        criteria: list[ReportCriterionDetailDto] = []
        steps: list[ReportStepDetailDto] = []
        if latest_evaluation:
            criteria = _criterion_details(session, latest_evaluation.evaluation.id)
            steps = _step_details(session, latest_evaluation.evaluation.id)

        evaluation = latest_evaluation.evaluation if latest_evaluation else None
        return ReportPageDetailDto(
            **row.dict(),
            first_500_words=page.first_500_words,
            error=page.error,
            provider=evaluation.provider if evaluation else None,
            model=evaluation.model if evaluation else None,
            started_at=evaluation.started_at if evaluation else None,
            finished_at=evaluation.finished_at if evaluation else None,
            recommended_actions=_clean_recommended_actions(row.gaps),
            criteria=criteria,
            steps=steps,
        )


def _find_pages(
    session: Session,
    project_id: UUID,
    search: str | None,
    status: str | None,
    limit: int,
    offset: int,
) -> list[URL]:
    stmt = _page_filter_stmt(project_id=project_id, search=search, status=status)
    stmt = stmt.order_by(URL.last_crawled.desc().nullslast(), URL.updated_at.desc())
    stmt = stmt.limit(limit).offset(offset)
    return list(session.scalars(stmt).all())


def _count_pages(
    session: Session,
    project_id: UUID,
    search: str | None,
    status: str | None,
) -> int:
    filtered = _page_filter_stmt(project_id=project_id, search=search, status=status).subquery()
    return session.scalar(select(func.count()).select_from(filtered)) or 0


def _page_filter_stmt(
    project_id: UUID,
    search: str | None,
    status: str | None,
) -> Select[tuple[URL]]:
    stmt: Select[tuple[URL]] = select(URL).where(URL.project_id == project_id)

    if status:
        stmt = stmt.where(URL.status == status)

    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(or_(URL.url.ilike(pattern), URL.h1.ilike(pattern)))

    return stmt


def _build_status_counts(session: Session, project_id: UUID) -> dict[str, int]:
    rows = session.execute(
        select(URL.status, func.count()).where(URL.project_id == project_id).group_by(URL.status)
    ).all()
    counts = {"total": 0, "pending": 0, "processing": 0, "done": 0, "failed": 0}

    for status, count in rows:
        key = getattr(status, "value", str(status))
        if key in counts:
            counts[key] = count
        counts["total"] += count

    return counts


def _find_latest_evaluations(
    session: Session,
    project_id: UUID,
    url_ids: list[UUID],
) -> dict[UUID, LatestEvaluation]:
    if not url_ids:
        return {}

    rows = session.execute(
        select(LLMPageEvaluationRun, LLMContentType)
        .outerjoin(LLMContentType, LLMContentType.id == LLMPageEvaluationRun.content_type_id)
        .where(LLMPageEvaluationRun.project_id == project_id)
        .where(LLMPageEvaluationRun.url_id.in_(url_ids))
        .order_by(
            LLMPageEvaluationRun.url_id,
            LLMPageEvaluationRun.started_at.desc(),
            LLMPageEvaluationRun.created_at.desc(),
        )
    ).all()

    by_url_id: dict[UUID, LatestEvaluation] = {}
    for evaluation, content_type in rows:
        by_url_id.setdefault(
            evaluation.url_id,
            LatestEvaluation(evaluation=evaluation, content_type=content_type),
        )
    return by_url_id


def _scored_pages_stmt(project_id: UUID):
    latest = _latest_evaluation_rows(project_id=project_id)
    return (
        select(func.count(latest.c.url_id))
        .where(latest.c.evaluation_rank == 1)
        .where(latest.c.status.in_(["completed", "partial"]))
    )


def _latest_evaluation_rows(project_id: UUID):
    return (
        select(
            LLMPageEvaluationRun.url_id.label("url_id"),
            LLMPageEvaluationRun.status.label("status"),
            LLMPageEvaluationRun.final_score.label("final_score"),
            func.row_number()
            .over(
                partition_by=LLMPageEvaluationRun.url_id,
                order_by=(
                    LLMPageEvaluationRun.started_at.desc(),
                    LLMPageEvaluationRun.created_at.desc(),
                ),
            )
            .label("evaluation_rank"),
        )
        .where(LLMPageEvaluationRun.project_id == project_id)
        .subquery()
    )


def _page_to_row_dto(
    page: URL,
    latest_evaluation: LatestEvaluation | None,
) -> ReportPageRowDto:
    gaps = latest_evaluation.evaluation.gaps if latest_evaluation else []

    return ReportPageRowDto(
        page_id=str(page.id),
        url=page.url,
        title=page.h1,
        h1=page.h1,
        status=getattr(page.status, "value", str(page.status)),
        last_crawled=page.last_crawled,
        score=None,
        stars=None,
        content_type=latest_evaluation.content_type.name if latest_evaluation and latest_evaluation.content_type else None,
        summary=latest_evaluation.evaluation.summary if latest_evaluation else None,
        gaps=[_redact_secret_text(gap) for gap in gaps if isinstance(gap, str)],
        score_status=_resolve_score_status(page=page, latest_evaluation=latest_evaluation),
    )


def _criterion_details(session: Session, evaluation_run_id: UUID) -> list[ReportCriterionDetailDto]:
    rows = session.execute(
        select(LLMCriterion, LLMStepResult)
        .join(LLMStepRun, LLMStepRun.criterion_id == LLMCriterion.id)
        .join(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
        .where(LLMStepRun.page_evaluation_run_id == evaluation_run_id)
        .where(LLMStepResult.score.is_not(None))
        .order_by(LLMCriterion.sort_order, LLMStepRun.started_at.desc())
    ).all()

    seen: set[UUID] = set()
    details: list[ReportCriterionDetailDto] = []
    for criterion, result in rows:
        if criterion.id in seen:
            continue
        seen.add(criterion.id)
        normalized = _score_ratio_to_100(result.score, result.score_max)
        details.append(
            ReportCriterionDetailDto(
                criterion_code=criterion.code,
                criterion_name=criterion.name,
                score=result.score,
                score_max=result.score_max,
                normalized_score=normalized,
                summary=result.summary,
                gaps=result.gaps,
                recommendations=result.recommendations,
            )
        )
    return details


def _step_details(session: Session, evaluation_run_id: UUID) -> list[ReportStepDetailDto]:
    rows = session.execute(
        select(LLMStepRun, LLMStepResult, LLMCriterion)
        .outerjoin(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
        .outerjoin(LLMCriterion, LLMCriterion.id == LLMStepRun.criterion_id)
        .where(LLMStepRun.page_evaluation_run_id == evaluation_run_id)
        .order_by(LLMStepRun.started_at)
    ).all()
    return [
        ReportStepDetailDto(
            step_code=step_run.step_code,
            criterion_code=criterion.code if criterion else None,
            status=step_run.status,
            parse_status=result.parse_status if result else None,
            score=result.score if result else None,
            score_max=result.score_max if result else None,
            prompt_template=step_run.prompt_template,
            rendered_prompt=step_run.rendered_prompt,
            raw_response=_redact_secret_text(result.raw_response) if result else None,
            parsed_output=result.parsed_output if result else None,
        )
        for step_run, result, criterion in rows
    ]


def _project_to_dto(project: Project) -> ReportProjectDto:
    return ReportProjectDto(
        id=str(project.id),
        name=project.name,
        domain=project.domain,
        website_url=project.website_url,
    )


def _resolve_score_status(
    page: URL,
    latest_evaluation: LatestEvaluation | None,
) -> ScoreStatus:
    if latest_evaluation is not None:
        if latest_evaluation.evaluation.status == "completed":
            return "completed"
        if latest_evaluation.evaluation.status == "partial":
            return "partial"
        if latest_evaluation.evaluation.status == "failed":
            return "failed"
        return "pending"

    page_status = getattr(page.status, "value", str(page.status))
    if page_status == "done":
        return "pending"

    return "not_available"


def _normalize_score(score: Any) -> float | None:
    if score is None:
        return None
    return round(float(score), 1)


def _score_ratio_to_100(score: float | None, score_max: float | None) -> float | None:
    if score is None:
        return None
    if score_max is None:
        return _normalize_score(score)
    if score_max == 0:
        return 0.0
    return round((score / score_max) * 100, 1)


def _clean_recommended_actions(gaps: list[str]) -> list[str]:
    return [
        _strip_action_prefix(gap)
        for gap in gaps
        if isinstance(gap, str) and _strip_action_prefix(gap)
    ]


def _strip_action_prefix(value: str) -> str:
    return re.sub(r"^\s*İçeriği güçlendir:\s*", "", value).strip()


def _redact_secret_text(value: str) -> str:
    redacted = re.sub(r"([?&]key=)[^&\s]+", r"\1[redacted]", value)
    redacted = re.sub(r"GEMINI_API_KEY=[^\\s]+", "GEMINI_API_KEY=[redacted]", redacted)
    return redacted
