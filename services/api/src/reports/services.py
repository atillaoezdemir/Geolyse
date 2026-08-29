from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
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
from packages.core.db.models.PageAuditRun import PageAuditRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.PageSignal import PageSignal, PageSignalStatus
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.URL import URL
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLContentSnapshotRepository import (
    URLContentSnapshotRepository,
    content_preview,
)
from packages.core.llm_pipeline.score_contract import AGGREGATION_METHOD, SCORE_CONTRACT_VERSION
from services.api.src.reports.schemas import (
    ReportPageAuditDto,
    ReportPageSignalDto,
    HistoricalCategoryScoreDto,
    HistoricalScorePointDto,
    ProjectScoreHistoryDto,
    ReportCriterionDetailDto,
    ReportHtmlEvaluationDto,
    ReportPageDetailDto,
    ReportPageListDto,
    ReportPageContentEvaluationDto,
    ReportPageRowDto,
    ReportPdfEvaluationDto,
    ReportPdfOverviewDto,
    ReportProjectDto,
    ReportProjectContentEvaluationDto,
    ReportStatusCountsDto,
    ReportStepDetailDto,
    ReportUnavailableInputDto,
    ScoreStatus,
)


@dataclass(frozen=True)
class LatestEvaluation:
    evaluation: LLMPageEvaluationRun
    content_type: LLMContentType | None


def get_project_score_history(project_id: str) -> ProjectScoreHistoryDto | None:
    """Return persisted site-level scores and their page-criterion breakdowns."""
    resolved_project_id = UUID(project_id)

    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=resolved_project_id)
        if project is None:
            return None

        evaluations = list(
            session.scalars(
                select(ProjectContentEvaluationRun)
                .where(ProjectContentEvaluationRun.project_id == resolved_project_id)
                .where(ProjectContentEvaluationRun.status == "completed")
                .order_by(
                    ProjectContentEvaluationRun.finished_at.asc().nullslast(),
                    ProjectContentEvaluationRun.created_at.asc(),
                )
            ).all()
        )
        page_evaluation_ids = {
            page_evaluation_id
            for evaluation in evaluations
            for value in evaluation.page_evaluation_run_ids
            if (page_evaluation_id := _safe_uuid(value)) is not None
        }
        category_rows: Sequence[
            tuple[UUID | None, str, str | None, float | None, float | None]
        ] = ()
        if page_evaluation_ids:
            category_rows = session.execute(
                select(
                    LLMStepRun.page_evaluation_run_id,
                    LLMCriterion.code,
                    LLMCriterion.name,
                    LLMStepResult.score,
                    LLMStepResult.score_max,
                )
                .join(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
                .join(LLMCriterion, LLMCriterion.id == LLMStepRun.criterion_id)
                .where(LLMStepRun.project_id == resolved_project_id)
                .where(LLMStepRun.page_evaluation_run_id.in_(page_evaluation_ids))
                .where(LLMStepResult.score.is_not(None))
                .order_by(LLMCriterion.sort_order, LLMCriterion.code)
            ).tuples().all()

        scores_by_page: dict[UUID, list[tuple[str, str, float]]] = {}
        for page_id, code, name, score, score_max in category_rows:
            normalized = _score_ratio_to_100(score, score_max)
            if page_id is None or normalized is None:
                continue
            scores_by_page.setdefault(page_id, []).append((code, name or code, normalized))

        points = []
        for evaluation in evaluations:
            grouped: dict[str, tuple[str, list[float]]] = {}
            for value in evaluation.page_evaluation_run_ids:
                page_id = _safe_uuid(value)
                if page_id is None:
                    continue
                for code, name, score in scores_by_page.get(page_id, []):
                    category_name, values = grouped.setdefault(code, (name, []))
                    values.append(score)
                    grouped[code] = (category_name, values)

            points.append(
                HistoricalScorePointDto(
                    analysis_at=evaluation.finished_at or evaluation.started_at,
                    evaluation_run_id=str(evaluation.id),
                    pipeline_run_id=(
                        str(evaluation.pipeline_run_id) if evaluation.pipeline_run_id else None
                    ),
                    overall_score=evaluation.final_score,
                    categories=[
                        HistoricalCategoryScoreDto(
                            code=code,
                            name=name,
                            score=round(sum(values) / len(values), 1),
                        )
                        for code, (name, values) in grouped.items()
                        if values
                    ],
                )
            )

        return ProjectScoreHistoryDto(project_id=str(project.id), points=points)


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
        snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(
            session=session,
            url_ids=[page.id for page in pages],
        )
        page_aggregates = _find_latest_page_aggregates(
            session=session,
            project_id=resolved_project_id,
            url_ids=[page.id for page in pages],
        )
        project_aggregate = _find_latest_project_aggregate(
            session=session,
            project_id=resolved_project_id,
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
                    snapshot=snapshots.get(page.id),
                    latest_evaluation=latest_evaluations.get(page.id),
                    page_aggregate=page_aggregates.get(page.id),
                )
                for page in pages
            ],
            project_content_evaluation=_project_content_evaluation_dto(project_aggregate),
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
        snapshot = URLContentSnapshotRepository.find_latest_by_url_id(session=session, url_id=page.id)
        row = _page_to_row_dto(
            page=page,
            snapshot=snapshot,
            latest_evaluation=latest_evaluation,
            page_aggregate=_find_latest_page_aggregates(
                session=session,
                project_id=resolved_project_id,
                url_ids=[page.id],
            ).get(page.id),
        )

        criteria: list[ReportCriterionDetailDto] = []
        steps: list[ReportStepDetailDto] = []
        if latest_evaluation:
            criteria = _criterion_details(session, latest_evaluation.evaluation.id)
            steps = _step_details(session, latest_evaluation.evaluation.id)

        evaluation = latest_evaluation.evaluation if latest_evaluation else None
        return ReportPageDetailDto(
            **row.dict(),
            content_preview=content_preview(snapshot.text_content if snapshot else None),
            error=page.error,
            provider=evaluation.provider if evaluation else None,
            model=evaluation.model if evaluation else None,
            started_at=evaluation.started_at if evaluation else None,
            finished_at=evaluation.finished_at if evaluation else None,
            recommended_actions=_clean_recommended_actions(row.gaps),
            criteria=criteria,
            steps=steps,
            html_evaluation=_html_evaluation_dto(evaluation),
            linked_pdf_evaluations=_linked_pdf_evaluation_dtos(
                session=session,
                project_id=resolved_project_id,
                url_id=page.id,
            ),
            page_audit=_page_audit_dto(session=session, url_id=page.id),
        )


def _page_audit_dto(session: Session, url_id: UUID) -> ReportPageAuditDto | None:
    """Latest rule-based audit of a page, with its findings."""
    audit_run = session.scalar(
        select(PageAuditRun)
        .where(PageAuditRun.url_id == url_id)
        .order_by(PageAuditRun.created_at.desc())
        .limit(1)
    )
    if audit_run is None:
        return None

    signals = list(
        session.scalars(
            select(PageSignal)
            .where(PageSignal.audit_run_id == audit_run.id)
            .order_by(PageSignal.signal_key, PageSignal.instance_key)
        ).all()
    )
    status_counts = Counter(signal.status for signal in signals)
    return ReportPageAuditDto(
        audit_run_id=str(audit_run.id),
        status=audit_run.status.value,
        audit_version=audit_run.audit_version,
        declared_language=audit_run.declared_language,
        detected_language=audit_run.detected_language,
        language_confidence=audit_run.language_confidence,
        completed_at=audit_run.completed_at,
        valid_count=status_counts[PageSignalStatus.VALID],
        missing_count=status_counts[PageSignalStatus.MISSING],
        not_applicable_count=status_counts[PageSignalStatus.NOT_APPLICABLE],
        signals=[
            ReportPageSignalDto(
                signal_key=signal.signal_key,
                instance_key=signal.instance_key,
                status=signal.status.value,
                detector=signal.detector,
                evidence_excerpt=signal.evidence_excerpt,
                details=signal.details or {},
            )
            for signal in signals
        ],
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
        latest_h1 = (
            select(URLContentSnapshot.h1)
            .where(URLContentSnapshot.url_id == URL.id)
            .order_by(
                URLContentSnapshot.fetched_at.desc().nullslast(),
                URLContentSnapshot.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        stmt = stmt.where(or_(URL.url.ilike(pattern), latest_h1.ilike(pattern)))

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
    snapshot: URLContentSnapshot | None,
    latest_evaluation: LatestEvaluation | None,
    page_aggregate: PageContentEvaluationRun | None = None,
) -> ReportPageRowDto:
    gaps = latest_evaluation.evaluation.gaps if latest_evaluation else []

    return ReportPageRowDto(
        page_id=str(page.id),
        url=page.url,
        title=snapshot.title if snapshot else None,
        h1=snapshot.h1 if snapshot else None,
        status=getattr(page.status, "value", str(page.status)),
        last_crawled=page.last_crawled,
        score=None,
        stars=None,
        content_type=latest_evaluation.content_type.name if latest_evaluation and latest_evaluation.content_type else None,
        summary=latest_evaluation.evaluation.summary if latest_evaluation else None,
        gaps=[_redact_secret_text(gap) for gap in gaps if isinstance(gap, str)],
        score_status=_resolve_score_status(page=page, latest_evaluation=latest_evaluation),
        pdf_overview=_pdf_overview_dto(page_aggregate),
        page_content_evaluation=_page_content_evaluation_dto(page_aggregate),
    )


def _find_latest_page_aggregates(
    session: Session,
    project_id: UUID,
    url_ids: list[UUID],
) -> dict[UUID, PageContentEvaluationRun]:
    if not url_ids:
        return {}
    rows = list(
        session.scalars(
            select(PageContentEvaluationRun)
            .where(PageContentEvaluationRun.project_id == project_id)
            .where(PageContentEvaluationRun.url_id.in_(url_ids))
            .order_by(
                PageContentEvaluationRun.url_id,
                PageContentEvaluationRun.started_at.desc(),
                PageContentEvaluationRun.created_at.desc(),
            )
        ).all()
    )
    by_url_id: dict[UUID, PageContentEvaluationRun] = {}
    for row in rows:
        by_url_id.setdefault(row.url_id, row)
    return by_url_id


def _find_latest_project_aggregate(
    session: Session,
    project_id: UUID,
) -> ProjectContentEvaluationRun | None:
    return session.scalar(
        select(ProjectContentEvaluationRun)
        .where(ProjectContentEvaluationRun.project_id == project_id)
        .order_by(
            ProjectContentEvaluationRun.started_at.desc(),
            ProjectContentEvaluationRun.created_at.desc(),
        )
        .limit(1)
    )


def _html_evaluation_dto(
    evaluation: LLMPageEvaluationRun | None,
) -> ReportHtmlEvaluationDto | None:
    if evaluation is None:
        return None
    return ReportHtmlEvaluationDto(
        evaluation_run_id=str(evaluation.id),
        status=evaluation.status,
        score=evaluation.final_score,
        score_max=evaluation.final_score_max,
        summary=evaluation.summary,
        gaps=_safe_strings(evaluation.gaps),
        recommendations=_safe_strings(evaluation.recommendations),
    )


def _pdf_overview_dto(
    evaluation: PageContentEvaluationRun | None,
) -> ReportPdfOverviewDto | None:
    if evaluation is None:
        return None
    overview = evaluation.result_payload.get("pdf_overview")
    if not isinstance(overview, dict):
        return None
    return ReportPdfOverviewDto(
        status=str(overview.get("status") or evaluation.status),
        pdf_count=_safe_int(overview.get("pdf_count")),
        completed_count=_safe_int(overview.get("completed_count")),
        overall_score=_safe_float(overview.get("overall_score")),
        summary=_safe_string(overview.get("summary")),
        strengths=_safe_strings(overview.get("strengths")),
        gaps=_safe_strings(overview.get("gaps")),
        recommendations=_safe_objects(overview.get("recommendations")),
    )


def _page_content_evaluation_dto(
    evaluation: PageContentEvaluationRun | None,
) -> ReportPageContentEvaluationDto | None:
    if evaluation is None:
        return None
    combined = evaluation.result_payload.get("combined_page_evaluation")
    combined_payload = combined if isinstance(combined, dict) else {}
    completeness = _input_completeness(evaluation.result_payload)
    return ReportPageContentEvaluationDto(
        evaluation_run_id=str(evaluation.id),
        status=evaluation.status,
        score=evaluation.final_score,
        summary=evaluation.summary,
        html_strengths=_safe_strings(combined_payload.get("html_strengths")),
        html_gaps=_safe_strings(combined_payload.get("html_gaps")),
        pdf_contributions=_safe_strings(combined_payload.get("pdf_contributions")),
        cross_content_issues=_safe_strings(combined_payload.get("cross_content_issues")),
        recommendations=_safe_objects(combined_payload.get("recommendations")),
        provider=evaluation.provider,
        model=evaluation.model,
        input_tokens=evaluation.input_tokens,
        output_tokens=evaluation.output_tokens,
        total_tokens=evaluation.total_tokens,
        estimated_cost=evaluation.estimated_cost,
        cost_currency=evaluation.cost_currency,
        linked_pdf_count=_safe_int(completeness.get("linked_pdf_count")),
        included_pdf_count=_safe_int(completeness.get("included_pdf_count")),
        unavailable_pdf_count=_safe_int(completeness.get("unavailable_pdf_count")),
        unavailable_pdfs=_unavailable_input_dtos(completeness.get("unavailable_pdfs")),
    )


def _project_content_evaluation_dto(
    evaluation: ProjectContentEvaluationRun | None,
) -> ReportProjectContentEvaluationDto | None:
    if evaluation is None:
        return None
    completeness = _input_completeness(evaluation.result_payload)
    return ReportProjectContentEvaluationDto(
        evaluation_run_id=str(evaluation.id),
        status=evaluation.status,
        score=evaluation.final_score,
        summary=evaluation.summary,
        strongest_topics=_safe_strings(evaluation.result_payload.get("strongest_topics")),
        recurring_gaps=_safe_strings(evaluation.result_payload.get("recurring_gaps")),
        prioritized_recommendations=_safe_objects(
            evaluation.result_payload.get("prioritized_recommendations")
        ),
        page_count=len(evaluation.page_evaluation_run_ids),
        provider=evaluation.provider,
        model=evaluation.model,
        input_tokens=evaluation.input_tokens,
        output_tokens=evaluation.output_tokens,
        total_tokens=evaluation.total_tokens,
        estimated_cost=evaluation.estimated_cost,
        cost_currency=evaluation.cost_currency,
        requested_page_count=_safe_int(completeness.get("requested_page_count")),
        included_page_count=_safe_int(completeness.get("included_page_count")),
        unavailable_page_count=_safe_int(completeness.get("unavailable_page_count")),
        unavailable_pages=_unavailable_input_dtos(completeness.get("unavailable_pages")),
        summary_status=_safe_string(evaluation.result_payload.get("summary_status")),
    )


def _linked_pdf_evaluation_dtos(
    session: Session,
    project_id: UUID,
    url_id: UUID,
) -> list[ReportPdfEvaluationDto]:
    documents = list(
        session.scalars(
            select(PdfDocument)
            .join(PdfDocumentSource, PdfDocumentSource.pdf_document_id == PdfDocument.id)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocumentSource.source_page_id == url_id)
            .order_by(PdfDocument.pdf_url)
        ).all()
    )
    results: list[ReportPdfEvaluationDto] = []
    for document in documents:
        snapshot = session.scalar(
            select(PdfContentSnapshot)
            .where(PdfContentSnapshot.pdf_document_id == document.id)
            .where(PdfContentSnapshot.extractor_version.like("%+normalize-v1"))
            .where(PdfContentSnapshot.is_complete.is_(True))
            .order_by(
                PdfContentSnapshot.fetched_at.desc().nullslast(),
                PdfContentSnapshot.created_at.desc(),
            )
            .limit(1)
        )
        evaluation = None
        if snapshot is not None:
            evaluation = session.scalar(
                select(PdfLlmEvaluationRun)
                .where(PdfLlmEvaluationRun.pdf_content_snapshot_id == snapshot.id)
                .order_by(
                    PdfLlmEvaluationRun.started_at.desc(),
                    PdfLlmEvaluationRun.created_at.desc(),
                )
                .limit(1)
            )
        payload = evaluation.result_payload if evaluation is not None else {}
        results.append(
            ReportPdfEvaluationDto(
                evaluation_run_id=str(evaluation.id) if evaluation else None,
                pdf_document_id=str(document.id),
                title=(snapshot.title or snapshot.file_name) if snapshot else None,
                url=(snapshot.final_url if snapshot and snapshot.final_url else document.pdf_url),
                status=evaluation.status if evaluation else "pending",
                score=evaluation.final_score if evaluation else None,
                summary=evaluation.executive_summary if evaluation else None,
                strengths=_safe_strings(payload.get("strongest_topics")),
                gaps=_safe_strings(evaluation.gaps) if evaluation else [],
                recommendations=_safe_objects(evaluation.recommendations) if evaluation else [],
                extraction_quality_issues=_safe_strings(
                    payload.get("extraction_quality_issues")
                ),
                input_tokens=evaluation.input_tokens if evaluation else 0,
                output_tokens=evaluation.output_tokens if evaluation else 0,
                total_tokens=evaluation.total_tokens if evaluation else 0,
                estimated_cost=evaluation.estimated_cost if evaluation else None,
                cost_currency=evaluation.cost_currency if evaluation else None,
                error_message=evaluation.error_message if evaluation else document.error,
            )
        )
    return results


def _input_completeness(payload: dict[str, object]) -> dict[str, object]:
    value = payload.get("input_completeness")
    return value if isinstance(value, dict) else {}


def _unavailable_input_dtos(value: object) -> list[ReportUnavailableInputDto]:
    if not isinstance(value, list):
        return []
    results: list[ReportUnavailableInputDto] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        status = _safe_string(item.get("status"))
        reason = _safe_string(item.get("reason"))
        if status is None or reason is None:
            continue
        results.append(
            ReportUnavailableInputDto(
                status=status,
                reason=reason,
                pdf_document_id=_safe_string(item.get("pdf_document_id")),
                evaluation_run_id=_safe_string(item.get("evaluation_run_id")),
                url_id=_safe_string(item.get("url_id")),
                url=_safe_string(item.get("url")),
            )
        )
    return results


def _safe_string(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _safe_strings(value: object) -> list[str]:
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


def _safe_objects(value: object) -> list[object]:
    return list(value) if isinstance(value, list) else []


def _safe_int(value: object) -> int:
    return int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else 0


def _safe_float(value: object) -> float | None:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _safe_uuid(value: object) -> UUID | None:
    try:
        return UUID(str(value))
    except (TypeError, ValueError):
        return None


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
            raw_response=_redact_secret_text(result.raw_response)
            if result and result.raw_response
            else None,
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
