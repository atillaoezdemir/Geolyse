from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
import os
import re
from typing import Any
from uuid import UUID

from sqlalchemy import Select, and_, case, func, or_, select
from sqlalchemy.orm import Session, defer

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
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.pipeline_runs import PipelineRunStatus
from packages.core.db.models.RecommendationTask import RecommendationPriority, RecommendationStatus, RecommendationTask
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
    HistoricalScoreBandDto,
    HistoricalScorePointDto,
    ProjectScoreHistoryDto,
    ReportCriterionDetailDto,
    ReportHtmlEvaluationDto,
    ReportPageDetailDto,
    ReportPageListDto,
    ReportPageContentEvaluationDto,
    ReportPageRowDto,
    ReportActionDto,
    ReportScoreProvenanceDto,
    DashboardPageMoverDto,
    DashboardScoreBandDto,
    ProjectDashboardAnalyticsDto,
    WorkspaceOverviewDto,
    WorkspaceProjectRunPointDto,
    WorkspaceProjectSummaryDto,
    ReportPdfEvaluationDto,
    ReportPdfDetailDto,
    ReportPdfListDto,
    ReportPdfOverviewDto,
    ReportPdfRowDto,
    ReportPdfSourcePageDto,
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


_PAGE_SORT_FIELDS = {
    "title",
    "url",
    "score",
    "score_status",
    "crawl_status",
    "content_type",
    "pdf_count",
    "pdf_score",
    "last_crawled",
    "last_analyzed",
    "open_recommendations",
    "highest_priority",
}


def get_workspace_overview() -> WorkspaceOverviewDto:
    """Build the workspace dashboard from fixed, project-grouped queries.

    This intentionally avoids calling any project-scoped report helper in a loop.  Each
    aggregate covers every project, so query count remains stable as the portfolio grows.
    """
    with get_session() as session:
        projects = list(session.scalars(select(Project).order_by(Project.name.asc())).all())
        project_ids = [project.id for project in projects]
        if not project_ids:
            return WorkspaceOverviewDto(
                project_count=0, portfolio_score=None, scored_pages=0, total_pages=0,
                score_coverage=None, active_analyses=0, crawl_pdf_failures=0,
                open_actions=0, high_priority_actions=0, projects=[],
            )

        url_rows = session.execute(
            select(URL.project_id, URL.status, func.count(URL.id))
            .where(URL.project_id.in_(project_ids))
            .group_by(URL.project_id, URL.status)
        ).all()
        urls_by_project: dict[UUID, dict[str, int]] = {
            project_id: {"total": 0, "done": 0, "failed": 0} for project_id in project_ids
        }
        for project_id, status, count in url_rows:
            bucket = urls_by_project[project_id]
            key = getattr(status, "value", str(status))
            bucket["total"] += int(count)
            if key in {"done", "failed"}:
                bucket[key] = int(count)

        pdf_rows = session.execute(
            select(
                PdfDocument.project_id,
                func.count(PdfDocument.id),
                func.sum(case((PdfDocument.status == "failed", 1), else_=0)),
            )
            .where(PdfDocument.project_id.in_(project_ids))
            .where(PdfDocument.is_within_project_limit.is_(True))
            .group_by(PdfDocument.project_id)
        ).all()
        pdfs_by_project = {
            project_id: {"total": int(total), "failed": int(failed or 0), "parsed": 0}
            for project_id, total, failed in pdf_rows
        }
        for project_id in project_ids:
            pdfs_by_project.setdefault(project_id, {"total": 0, "failed": 0, "parsed": 0})
        parsed_rows = session.execute(
            select(PdfDocument.project_id, func.count(func.distinct(PdfContentSnapshot.pdf_document_id)))
            .join(PdfContentSnapshot, PdfContentSnapshot.pdf_document_id == PdfDocument.id)
            .where(PdfDocument.project_id.in_(project_ids))
            .where(PdfDocument.is_within_project_limit.is_(True))
            .group_by(PdfDocument.project_id)
        ).all()
        for project_id, parsed in parsed_rows:
            pdfs_by_project[project_id]["parsed"] = int(parsed)

        evaluation_rank = func.row_number().over(
            partition_by=ProjectContentEvaluationRun.project_id,
            order_by=(
                ProjectContentEvaluationRun.finished_at.desc().nullslast(),
                ProjectContentEvaluationRun.created_at.desc(),
            ),
        ).label("rank")
        ranked_evaluations = (
            select(
                ProjectContentEvaluationRun.project_id,
                ProjectContentEvaluationRun.id,
                ProjectContentEvaluationRun.pipeline_run_id,
                ProjectContentEvaluationRun.final_score,
                ProjectContentEvaluationRun.page_evaluation_run_ids,
                ProjectContentEvaluationRun.finished_at,
                ProjectContentEvaluationRun.created_at,
                evaluation_rank,
            )
            .where(ProjectContentEvaluationRun.project_id.in_(project_ids))
            .where(ProjectContentEvaluationRun.status == "completed")
            .subquery()
        )
        evaluation_rows = session.execute(
            select(ranked_evaluations).where(ranked_evaluations.c.rank <= 6)
            .order_by(ranked_evaluations.c.project_id, ranked_evaluations.c.rank)
        ).mappings().all()
        evaluations_by_project: dict[UUID, list[dict[str, Any]]] = {project_id: [] for project_id in project_ids}
        for row in evaluation_rows:
            evaluations_by_project[row["project_id"]].append(dict(row))

        run_rank = func.row_number().over(
            partition_by=PipelineRun.project_id,
            order_by=PipelineRun.created_at.desc(),
        ).label("rank")
        ranked_runs = (
            select(
                PipelineRun.project_id, PipelineRun.status, PipelineRun.current_stage,
                PipelineRun.completed_at, PipelineRun.started_at, PipelineRun.created_at, run_rank,
            )
            .where(PipelineRun.project_id.in_(project_ids))
            .subquery()
        )
        run_rows = session.execute(
            select(ranked_runs).where(ranked_runs.c.rank == 1)
        ).mappings().all()
        latest_runs = {row["project_id"]: dict(row) for row in run_rows}

        action_rows = session.execute(
            select(
                RecommendationTask.project_id,
                func.count(RecommendationTask.id),
                func.sum(case((RecommendationTask.priority == RecommendationPriority.HIGH, 1), else_=0)),
            )
            .where(RecommendationTask.project_id.in_(project_ids))
            .where(RecommendationTask.is_current.is_(True))
            .where(RecommendationTask.status == RecommendationStatus.OPEN)
            .group_by(RecommendationTask.project_id)
        ).all()
        actions_by_project = {
            project_id: {"open": int(open_count), "high": int(high_count or 0)}
            for project_id, open_count, high_count in action_rows
        }

        pdf_score_rows = session.execute(
            select(PdfLlmEvaluationRun.project_id, func.avg(PdfLlmEvaluationRun.final_score))
            .where(PdfLlmEvaluationRun.project_id.in_(project_ids))
            .where(PdfLlmEvaluationRun.status == "completed")
            .where(PdfLlmEvaluationRun.final_score.is_not(None))
            .group_by(PdfLlmEvaluationRun.project_id)
        ).all()
        pdf_scores = {project_id: round(float(score), 1) for project_id, score in pdf_score_rows if score is not None}

        # Multi-source cost aggregation: PipelineRun + ProjectContentEvaluationRun
        pr_cost_rows = session.execute(
            select(
                PipelineRun.project_id,
                func.sum(PipelineRun.estimated_cost),
            )
            .where(PipelineRun.project_id.in_(project_ids))
            .where(PipelineRun.estimated_cost.is_not(None))
            .group_by(PipelineRun.project_id)
        ).all()
        pce_cost_rows = session.execute(
            select(
                ProjectContentEvaluationRun.project_id,
                func.sum(ProjectContentEvaluationRun.estimated_cost),
            )
            .where(ProjectContentEvaluationRun.project_id.in_(project_ids))
            .where(ProjectContentEvaluationRun.estimated_cost.is_not(None))
            .group_by(ProjectContentEvaluationRun.project_id)
        ).all()

        costs_by_project: dict[UUID, float] = {}
        for pid, cost in pr_cost_rows:
            if cost is not None:
                costs_by_project[pid] = round(float(cost), 4)
        for pid, cost in pce_cost_rows:
            if cost is not None:
                costs_by_project[pid] = max(costs_by_project.get(pid, 0.0), round(float(cost), 4))

        # Real Gemini token calculation ($0.25 / 1M input tokens, $1.50 / 1M output tokens)
        page_token_rows = session.execute(
            select(
                PageContentEvaluationRun.project_id,
                func.sum(PageContentEvaluationRun.input_tokens),
                func.sum(PageContentEvaluationRun.output_tokens),
            )
            .where(PageContentEvaluationRun.project_id.in_(project_ids))
            .group_by(PageContentEvaluationRun.project_id)
        ).all()
        pce_token_rows = session.execute(
            select(
                ProjectContentEvaluationRun.project_id,
                func.sum(ProjectContentEvaluationRun.input_tokens),
                func.sum(ProjectContentEvaluationRun.output_tokens),
            )
            .where(ProjectContentEvaluationRun.project_id.in_(project_ids))
            .group_by(ProjectContentEvaluationRun.project_id)
        ).all()
        pdf_token_rows = session.execute(
            select(
                PdfLlmEvaluationRun.project_id,
                func.sum(PdfLlmEvaluationRun.input_tokens + PdfLlmEvaluationRun.aggregation_input_tokens),
                func.sum(PdfLlmEvaluationRun.output_tokens + PdfLlmEvaluationRun.aggregation_output_tokens),
            )
            .where(PdfLlmEvaluationRun.project_id.in_(project_ids))
            .where(PdfLlmEvaluationRun.status == "completed")
            .group_by(PdfLlmEvaluationRun.project_id)
        ).all()

        input_rate = float(os.getenv("GEMINI_INPUT_USD_PER_MILLION_TOKENS", "0.25"))
        output_rate = float(os.getenv("GEMINI_OUTPUT_USD_PER_MILLION_TOKENS", "1.50"))

        for pid, inp, out in list(page_token_rows) + list(pce_token_rows) + list(pdf_token_rows):
            total_inp = inp or 0
            total_out = out or 0
            if total_inp > 0 or total_out > 0:
                calc_cost = round((total_inp * input_rate + total_out * output_rate) / 1_000_000, 4)
                costs_by_project[pid] = max(costs_by_project.get(pid, 0.0), calc_cost)

        result_projects: list[WorkspaceProjectSummaryDto] = []
        for project in projects:
            evaluations = evaluations_by_project[project.id]
            current = evaluations[0] if evaluations else None
            previous = evaluations[1] if len(evaluations) > 1 else None
            score = float(current["final_score"]) if current and current["final_score"] is not None else None
            previous_score = float(previous["final_score"]) if previous and previous["final_score"] is not None else None
            scored_pages = len(current["page_evaluation_run_ids"] or []) if current else 0
            urls = urls_by_project[project.id]
            pdfs = pdfs_by_project[project.id]
            actions = actions_by_project.get(project.id, {"open": 0, "high": 0})
            run = latest_runs.get(project.id)
            history = [
                WorkspaceProjectRunPointDto(
                    analysis_at=row["finished_at"] or row["created_at"],
                    score=float(row["final_score"]) if row["final_score"] is not None else None,
                )
                for row in reversed(evaluations)
            ]
            project_cost = costs_by_project.get(project.id, 0.0)

            result_projects.append(WorkspaceProjectSummaryDto(
                project=_project_to_dto(project), score=score, previous_score=previous_score,
                score_delta=(round(score - previous_score, 1) if score is not None and previous_score is not None else None),
                scored_pages=scored_pages, total_pages=urls["total"],
                score_coverage=(round((scored_pages / urls["total"]) * 100, 1) if urls["total"] else None),
                urls_done=urls["done"], urls_total=urls["total"], urls_failed=urls["failed"],
                pdfs_parsed=pdfs["parsed"], pdfs_total=pdfs["total"], pdfs_failed=pdfs["failed"],
                pdf_score_average=pdf_scores.get(project.id), open_actions=actions["open"],
                high_priority_actions=actions["high"],
                latest_run_status=(getattr(run["status"], "value", run["status"]) if run else None),
                latest_run_stage=(run["current_stage"] if run else None),
                latest_run_at=((run["completed_at"] or run["started_at"] or run["created_at"]) if run else None),
                history=history,
                estimated_cost=project_cost,
            ))

        result_projects.sort(key=lambda item: (item.score is None, -(item.score or 0), item.project.name.lower()))
        scored = [item.score for item in result_projects if item.score is not None]
        total_pages = sum(item.total_pages for item in result_projects)
        total_scored_pages = sum(item.scored_pages for item in result_projects)
        return WorkspaceOverviewDto(
            project_count=len(result_projects), portfolio_score=(round(sum(scored) / len(scored), 1) if scored else None),
            scored_pages=total_scored_pages, total_pages=total_pages,
            score_coverage=(round((total_scored_pages / total_pages) * 100, 1) if total_pages else None),
            active_analyses=sum(1 for item in result_projects if item.latest_run_status in {"QUEUED", "RUNNING"}),
            crawl_pdf_failures=sum(item.urls_failed + item.pdfs_failed for item in result_projects),
            open_actions=sum(item.open_actions for item in result_projects),
            high_priority_actions=sum(item.high_priority_actions for item in result_projects),
            projects=result_projects,
            total_spend=round(sum(costs_by_project.values()), 2) if costs_by_project else 0.0,
            cost_currency="USD",
        )


def get_project_pdf_documents(
    project_id: str,
    search: str | None = None,
    status: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> ReportPdfListDto | None:
    resolved_project_id = UUID(project_id)
    normalized_limit = max(1, min(limit, 100))
    normalized_offset = max(0, offset)

    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=resolved_project_id)
        if project is None:
            return None

        statement = (
            select(PdfDocument)
            .where(PdfDocument.project_id == resolved_project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
        )
        if search:
            needle = f"%{search.strip()}%"
            latest_title = (
                select(PdfContentSnapshot.title)
                .where(PdfContentSnapshot.pdf_document_id == PdfDocument.id)
                .order_by(
                    PdfContentSnapshot.fetched_at.desc().nullslast(),
                    PdfContentSnapshot.created_at.desc(),
                )
                .limit(1)
                .scalar_subquery()
            )
            statement = statement.where(
                or_(PdfDocument.pdf_url.ilike(needle), latest_title.ilike(needle))
            )
        if status:
            statement = statement.where(PdfDocument.status == status)

        total = session.scalar(select(func.count()).select_from(statement.subquery())) or 0
        status_rows = session.execute(
            select(PdfDocument.status, func.count())
            .where(PdfDocument.project_id == resolved_project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .group_by(PdfDocument.status)
        ).all()
        pdf_status_counts = {"total": 0, "pending": 0, "processing": 0, "done": 0, "failed": 0}
        for pdf_status, count in status_rows:
            key = getattr(pdf_status, "value", str(pdf_status))
            if key == "parsed":
                key = "done"
            elif key in {"ocr_pending", "ocr_processing"}:
                key = "processing"
            if key in pdf_status_counts:
                pdf_status_counts[key] = int(count)
            pdf_status_counts["total"] += int(count)
        score_sum, score_count = session.execute(
            select(func.coalesce(func.sum(PdfLlmEvaluationRun.final_score), 0), func.count(PdfLlmEvaluationRun.id))
            .join(PdfDocument, PdfDocument.id == PdfLlmEvaluationRun.pdf_document_id)
            .where(PdfLlmEvaluationRun.project_id == resolved_project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfLlmEvaluationRun.status == "completed")
            .where(PdfLlmEvaluationRun.final_score.is_not(None))
        ).one()
        documents = list(
            session.scalars(
                statement.order_by(PdfDocument.created_at.desc()).offset(normalized_offset).limit(normalized_limit)
            ).unique().all()
        )
        return ReportPdfListDto(
            project=_project_to_dto(project),
            total=int(total),
            limit=normalized_limit,
            offset=normalized_offset,
            status_counts=ReportStatusCountsDto(
                total=pdf_status_counts["total"], pending=pdf_status_counts["pending"], processing=pdf_status_counts["processing"],
                done=pdf_status_counts["done"], failed=pdf_status_counts["failed"], scored=int(score_count or 0),
            ),
            score_average=(round(float(score_sum) / int(score_count), 1) if score_count else None),
            documents=_pdf_rows_for_documents(session, documents),
        )


def get_project_pdf_document_detail(
    project_id: str,
    pdf_document_id: str,
) -> ReportPdfDetailDto | None:
    resolved_project_id = UUID(project_id)
    resolved_pdf_document_id = UUID(pdf_document_id)
    with get_session() as session:
        document = session.scalar(
            select(PdfDocument)
            .where(PdfDocument.id == resolved_pdf_document_id)
            .where(PdfDocument.project_id == resolved_project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
        )
        if document is None:
            return None
        row = _pdf_rows_for_documents(session, [document])[0]
        snapshot = _latest_pdf_snapshot(session, document.id)
        evaluation = _latest_pdf_evaluation(session, document.id, snapshot.id if snapshot else None)
        sources = list(
            session.execute(
                select(PdfDocumentSource, URL)
                .join(URL, URL.id == PdfDocumentSource.source_page_id)
                .where(PdfDocumentSource.pdf_document_id == document.id)
                .order_by(URL.url)
            ).all()
        )
        return ReportPdfDetailDto(
            **row.dict(),
            final_url=snapshot.final_url if snapshot else None,
            content_type=snapshot.content_type if snapshot else None,
            content_length=snapshot.content_length if snapshot else None,
            confidence=snapshot.confidence if snapshot else None,
            pages_needing_ocr=snapshot.pages_needing_ocr if snapshot else [],
            pages_ocr_processed=snapshot.pages_ocr_processed if snapshot else [],
            pages_with_tables=snapshot.pages_with_tables if snapshot else [],
            pages_with_columns=snapshot.pages_with_columns if snapshot else [],
            is_complex_layout=snapshot.is_complex_layout if snapshot else False,
            has_encoding_issues=snapshot.has_encoding_issues if snapshot else False,
            evaluation=_pdf_evaluation_dto(document, snapshot, evaluation),
            source_pages=[_pdf_source_page_dto(session, source, url) for source, url in sources],
        )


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

        # Resolve PageContentEvaluationRun IDs to their corresponding LLMPageEvaluationRun IDs
        content_to_html: dict[UUID, UUID] = {}
        if page_evaluation_ids:
            page_content_rows = session.execute(
                select(
                    PageContentEvaluationRun.id,
                    PageContentEvaluationRun.html_evaluation_run_id,
                ).where(PageContentEvaluationRun.id.in_(page_evaluation_ids))
            ).tuples().all()
            content_to_html = {
                content_id: html_id
                for content_id, html_id in page_content_rows
                if html_id is not None
            }

        all_eval_ids = page_evaluation_ids | set(content_to_html.values())

        page_scores_by_content: dict[UUID, float] = {}
        if page_evaluation_ids:
            page_score_rows = session.execute(
                select(PageContentEvaluationRun.id, PageContentEvaluationRun.final_score)
                .where(PageContentEvaluationRun.id.in_(page_evaluation_ids))
                .where(PageContentEvaluationRun.final_score.is_not(None))
            ).tuples().all()
            page_scores_by_content = {
                content_id: float(final_score)
                for content_id, final_score in page_score_rows
                if final_score is not None
            }

        category_rows: Sequence[
            tuple[UUID | None, str, str | None, float | None, float | None]
        ] = ()
        if all_eval_ids:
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
                .where(LLMStepRun.page_evaluation_run_id.in_(all_eval_ids))
                .where(LLMStepResult.score.is_not(None))
                .order_by(LLMCriterion.sort_order, LLMCriterion.code)
            ).tuples().all()

        scores_by_page: dict[UUID, list[tuple[str, str, float]]] = {}
        for page_id, code, name, score, score_max in category_rows:
            normalized = _score_ratio_to_100(score, score_max)
            if page_id is None or normalized is None:
                continue
            scores_by_page.setdefault(page_id, []).append((code, name or code, normalized))

        # A score point exists only when a project-content evaluation has completed.  Pipeline
        # runs also cover formal-report/PDF generation and must never create or re-date a score.
        points = []
        for evaluation in evaluations:
            grouped: dict[str, tuple[str, list[float]]] = {}
            for value in evaluation.page_evaluation_run_ids:
                page_id = _safe_uuid(value)
                if page_id is None:
                    continue
                target_html_id = content_to_html.get(page_id, page_id)
                page_scores = scores_by_page.get(target_html_id) or scores_by_page.get(page_id, [])
                for code, name, score in page_scores:
                    category_name, values = grouped.setdefault(code, (name, []))
                    values.append(score)
                    grouped[code] = (category_name, values)

            content_scores = [
                page_scores_by_content[page_id]
                for value in evaluation.page_evaluation_run_ids
                if (page_id := _safe_uuid(value)) is not None and page_id in page_scores_by_content
            ]
            score_bands = [
                ("0–19", 0, 20),
                ("20–39", 20, 40),
                ("40–59", 40, 60),
                ("60–79", 60, 80),
                ("80–100", 80, 101),
            ]

            points.append(
                HistoricalScorePointDto(
                    analysis_at=evaluation.finished_at or evaluation.started_at,
                    evaluation_run_id=str(evaluation.id),
                    pipeline_run_id=(str(evaluation.pipeline_run_id) if evaluation.pipeline_run_id else None),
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
                    page_count=len(content_scores),
                    score_bands=[
                        HistoricalScoreBandDto(
                            label=label,
                            count=sum(1 for score in content_scores if low <= score < high),
                        )
                        for label, low, high in score_bands
                    ],
                )
            )

        return ProjectScoreHistoryDto(project_id=str(project.id), points=points)


def get_project_dashboard_analytics(project_id: str) -> ProjectDashboardAnalyticsDto | None:
    """Return dashboard aggregates derived only from persisted successful evaluations."""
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
                .order_by(ProjectContentEvaluationRun.finished_at.desc().nullslast(), ProjectContentEvaluationRun.created_at.desc())
                .limit(2)
            ).all()
        )
        pipeline_runs = list(
            session.scalars(
                select(PipelineRun)
                .where(PipelineRun.project_id == resolved_project_id)
                .where(PipelineRun.status == PipelineRunStatus.SUCCEEDED)
                .order_by(
                    PipelineRun.completed_at.desc().nullslast(),
                    PipelineRun.created_at.desc(),
                )
            ).all()
        )
        current = evaluations[0] if evaluations else None
        previous = evaluations[1] if len(evaluations) > 1 else (evaluations[0] if len(pipeline_runs) > 1 and evaluations else None)
        current_pages = _dashboard_page_evaluations(session, current)
        previous_pages = _dashboard_page_evaluations(session, previous)
        current_pdf_scores = _dashboard_pdf_scores(session, resolved_project_id, current.pipeline_run_id if current else None)
        previous_pdf_scores = _dashboard_pdf_scores(session, resolved_project_id, (previous.pipeline_run_id if previous and previous != current else (pipeline_runs[1].id if len(pipeline_runs) > 1 else None)))
        current_html_ids = {row.html_evaluation_run_id for row in current_pages.values() if row.html_evaluation_run_id}
        previous_html_ids = {row.html_evaluation_run_id for row in previous_pages.values() if row.html_evaluation_run_id}
        current_open = _dashboard_open_recommendations(session, resolved_project_id, current_html_ids)
        previous_open = _dashboard_open_recommendations(session, resolved_project_id, previous_html_ids) if previous else None
        score_bands = _dashboard_score_bands([row.final_score for row in current_pages.values()])
        page_ids = set(current_pages) | set(previous_pages)
        urls = {row.id: row for row in session.scalars(select(URL).where(URL.id.in_(page_ids))).all()} if page_ids else {}
        snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(session, list(page_ids), load_content=False) if page_ids else {}
        movers = []
        for page_id in page_ids:
            current_page = current_pages.get(page_id)
            previous_page = previous_pages.get(page_id)
            current_score = current_page.final_score if current_page else None
            previous_score = previous_page.final_score if previous_page else None
            if current_score == previous_score:
                continue
            page = urls.get(page_id)
            if page is None:
                continue
            snapshot = snapshots.get(page_id)
            movers.append(DashboardPageMoverDto(
                page_id=str(page_id), title=snapshot.title if snapshot else None, url=page.url,
                previous_score=previous_score, current_score=current_score,
                delta=(round(current_score - previous_score, 1) if current_score is not None and previous_score is not None else None),
            ))
        movers.sort(key=lambda item: abs(item.delta or 0), reverse=True)

        # Calculate exact Gemini token spend (HTML pages + evaluated PDFs + project aggregation)
        page_tokens = session.execute(
            select(func.sum(PageContentEvaluationRun.input_tokens), func.sum(PageContentEvaluationRun.output_tokens))
            .where(PageContentEvaluationRun.project_id == resolved_project_id)
        ).first()
        pce_tokens = session.execute(
            select(func.sum(ProjectContentEvaluationRun.input_tokens), func.sum(ProjectContentEvaluationRun.output_tokens))
            .where(ProjectContentEvaluationRun.project_id == resolved_project_id)
        ).first()
        pdf_tokens = session.execute(
            select(
                func.sum(PdfLlmEvaluationRun.input_tokens + PdfLlmEvaluationRun.aggregation_input_tokens),
                func.sum(PdfLlmEvaluationRun.output_tokens + PdfLlmEvaluationRun.aggregation_output_tokens),
            )
            .where(PdfLlmEvaluationRun.project_id == resolved_project_id)
            .where(PdfLlmEvaluationRun.status == "completed")
        ).first()

        tot_inp = (page_tokens[0] or 0) + (pce_tokens[0] or 0) + (pdf_tokens[0] or 0) if (page_tokens and pce_tokens and pdf_tokens) else 0
        tot_out = (page_tokens[1] or 0) + (pce_tokens[1] or 0) + (pdf_tokens[1] or 0) if (page_tokens and pce_tokens and pdf_tokens) else 0

        input_rate = float(os.getenv("GEMINI_INPUT_USD_PER_MILLION_TOKENS", "0.25"))
        output_rate = float(os.getenv("GEMINI_OUTPUT_USD_PER_MILLION_TOKENS", "1.50"))
        project_cost = round((tot_inp * input_rate + tot_out * output_rate) / 1_000_000, 2) if (tot_inp > 0 or tot_out > 0) else 0.0

        return ProjectDashboardAnalyticsDto(
            project_id=str(project.id),
            current_evaluation_run_id=str(current.id) if current else None,
            previous_evaluation_run_id=str(previous.id) if previous else None,
            current_score=current.final_score if current else None,
            previous_score=previous.final_score if previous else None,
            score_delta=(round(current.final_score - previous.final_score, 1) if current and previous and current.final_score is not None and previous.final_score is not None else None),
            current_page_count=len(current_pages), previous_page_count=len(previous_pages),
            current_pdf_average=_average(current_pdf_scores), previous_pdf_average=_average(previous_pdf_scores),
            current_pdf_count=len(current_pdf_scores), previous_pdf_count=len(previous_pdf_scores),
            current_open_recommendations=current_open, previous_open_recommendations=previous_open,
            score_bands=score_bands, page_movers=movers[:10],
            estimated_cost=project_cost, cost_currency="USD",
        )


def _dashboard_page_evaluations(
    session: Session, evaluation: ProjectContentEvaluationRun | None
) -> dict[UUID, PageContentEvaluationRun]:
    if evaluation is None:
        return {}
    ids = [_safe_uuid(value) for value in evaluation.page_evaluation_run_ids]
    valid_ids = [value for value in ids if value is not None]
    if not valid_ids:
        return {}
    rows = session.scalars(
        select(PageContentEvaluationRun)
        .options(
            defer(PageContentEvaluationRun.prompt_template),
            defer(PageContentEvaluationRun.rendered_prompt),
            defer(PageContentEvaluationRun.raw_response),
        )
        .where(PageContentEvaluationRun.id.in_(valid_ids))
    ).all()
    return {row.url_id: row for row in rows if row.status in {"completed", "partial"}}


def _dashboard_pdf_scores(session: Session, project_id: UUID, pipeline_run_id: UUID | None) -> list[float]:
    query = (
        select(PdfLlmEvaluationRun.final_score)
        .where(PdfLlmEvaluationRun.project_id == project_id)
        .where(PdfLlmEvaluationRun.status == "completed")
        .where(PdfLlmEvaluationRun.final_score.is_not(None))
    )
    if pipeline_run_id is not None:
        scores = [float(score) for score in session.scalars(query.where(PdfLlmEvaluationRun.pipeline_run_id == pipeline_run_id)).all() if score is not None]
        if scores:
            return scores
    return [float(score) for score in session.scalars(query).all() if score is not None]


def _dashboard_open_recommendations(session: Session, project_id: UUID, evaluation_ids: set[UUID]) -> int:
    if not evaluation_ids:
        return 0
    return session.scalar(
        select(func.count()).select_from(RecommendationTask)
        .where(RecommendationTask.project_id == project_id)
        .where(RecommendationTask.is_current.is_(True))
        .where(RecommendationTask.status == RecommendationStatus.OPEN)
        .where(RecommendationTask.evaluation_run_id.in_(evaluation_ids))
    ) or 0


def _dashboard_score_bands(scores: list[float | None]) -> list[DashboardScoreBandDto]:
    ranges = [("0–19", 0, 19), ("20–39", 20, 39), ("40–59", 40, 59), ("60–79", 60, 79), ("80–100", 80, 100)]
    usable = [score for score in scores if score is not None]
    return [DashboardScoreBandDto(label=label, count=sum(lower <= score <= upper for score in usable)) for label, lower, upper in ranges]


def _average(scores: list[float]) -> float | None:
    return round(sum(scores) / len(scores), 1) if scores else None


def get_project_report_pages(
    project_id: str,
    search: str | None = None,
    status: str | None = None,
    limit: int = 50,
    offset: int = 0,
    sort_by: str = "title",
    sort_direction: str = "asc",
) -> ReportPageListDto | None:
    resolved_project_id = UUID(project_id)
    normalized_limit = max(1, min(limit, 100))
    normalized_offset = max(0, offset)

    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=resolved_project_id)
        if project is None:
            return None

        status_counts = _build_status_counts(session=session, project_id=resolved_project_id)
        if not search and not status:
            total_pages = status_counts["total"]
            project_total_pages = total_pages
        else:
            total_pages = _count_pages(
                session=session,
                project_id=resolved_project_id,
                search=search,
                status=status,
            )
            project_total_pages = status_counts["total"]

        scored_pages = session.scalar(_scored_pages_stmt(project_id=resolved_project_id)) or 0
        page_score_sum, page_score_count = _page_score_summary(
            session=session,
            project_id=resolved_project_id,
        )

        pages = _find_pages(
            session=session,
            project_id=resolved_project_id,
            search=search,
            status=status,
            limit=normalized_limit,
            offset=normalized_offset,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
        page_ids = [page.id for page in pages]
        latest_evaluations = _find_latest_evaluations(
            session=session,
            project_id=resolved_project_id,
            url_ids=page_ids,
        )
        snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(
            session=session,
            url_ids=page_ids,
            load_content=False,
        )
        page_aggregates = _find_latest_page_aggregates(
            session=session,
            project_id=resolved_project_id,
            url_ids=page_ids,
        )
        project_aggregate = _find_latest_project_aggregate(
            session=session,
            project_id=resolved_project_id,
        )

        recommendations = _recommendation_summary_by_page(
            session=session,
            project_id=resolved_project_id,
            url_ids=page_ids,
        )
        rows = [
            _page_to_row_dto(
                page=page,
                snapshot=snapshots.get(page.id),
                latest_evaluation=latest_evaluations.get(page.id),
                page_aggregate=page_aggregates.get(page.id),
                recommendation_summary=recommendations.get(page.id),
            )
            for page in pages
        ]
        normalized_sort_by = sort_by if sort_by in _PAGE_SORT_FIELDS else "title"
        normalized_direction = "desc" if sort_direction == "desc" else "asc"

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
            project_total_pages=project_total_pages,
            page_score_sum=page_score_sum,
            page_score_average=(round(page_score_sum / page_score_count, 1) if page_score_count else None),
            page_score_count=page_score_count,
            limit=normalized_limit,
            offset=normalized_offset,
            sort_by=normalized_sort_by,
            sort_direction=normalized_direction,
            pages=rows,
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
        page_aggregate = _find_latest_page_aggregates(
            session=session,
            project_id=resolved_project_id,
            url_ids=[page.id],
        ).get(page.id)
        row = _page_to_row_dto(
            page=page,
            snapshot=snapshot,
            latest_evaluation=latest_evaluation,
            page_aggregate=page_aggregate,
        )

        criteria: list[ReportCriterionDetailDto] = []
        steps: list[ReportStepDetailDto] = []
        if latest_evaluation:
            criteria = _criterion_details(session, latest_evaluation.evaluation.id)
            steps = _step_details(session, latest_evaluation.evaluation.id)

        evaluation = latest_evaluation.evaluation if latest_evaluation else None
        linked_pdfs = _linked_pdf_evaluation_dtos(
            session=session, project_id=resolved_project_id, url_id=page.id,
        )
        audit = _page_audit_dto(session=session, url_id=page.id)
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
            linked_pdf_evaluations=linked_pdfs,
            page_audit=audit,
            score_provenance=_score_provenance(row, criteria),
            source_pipeline_run_id=(str(page_aggregate.pipeline_run_id) if page_aggregate and page_aggregate.pipeline_run_id else None),
            actions=_page_actions(
                session=session, project_id=resolved_project_id, url_id=page.id,
                criteria=criteria, row=row, linked_pdfs=linked_pdfs, audit=audit,
            ),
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
    sort_by: str = "title",
    sort_direction: str = "asc",
) -> list[URL]:
    stmt = _page_filter_stmt(project_id=project_id, search=search, status=status)
    expression: Any

    if sort_by == "score":
        latest_page_content = _latest_page_content_rows(project_id=project_id)
        latest_html = _latest_evaluation_rows(project_id=project_id)
        usable_statuses = ["completed", "partial"]
        stmt = (
            stmt
            .outerjoin(
                latest_page_content,
                and_(
                    latest_page_content.c.url_id == URL.id,
                    latest_page_content.c.evaluation_rank == 1,
                ),
            )
            .outerjoin(
                latest_html,
                and_(
                    latest_html.c.url_id == URL.id,
                    latest_html.c.evaluation_rank == 1,
                ),
            )
        )
        expression = func.coalesce(
            case((latest_page_content.c.status.in_(usable_statuses), latest_page_content.c.final_score), else_=None),
            case((latest_html.c.status.in_(usable_statuses), latest_html.c.final_score), else_=None),
        )
    elif sort_by == "url":
        expression = URL.url
    elif sort_by == "crawl_status":
        expression = URL.status
    elif sort_by == "last_crawled":
        expression = URL.last_crawled
    elif sort_by == "pdf_count":
        expression = (
            select(func.count(PdfDocumentSource.id))
            .where(PdfDocumentSource.source_page_id == URL.id)
            .scalar_subquery()
        )
    elif sort_by == "open_recommendations":
        expression = (
            select(func.count(RecommendationTask.id))
            .where(RecommendationTask.url_id == URL.id)
            .where(RecommendationTask.is_current.is_(True))
            .where(RecommendationTask.status == RecommendationStatus.OPEN)
            .scalar_subquery()
        )
    else:
        latest_title = (
            select(URLContentSnapshot.title)
            .where(URLContentSnapshot.url_id == URL.id)
            .order_by(
                URLContentSnapshot.fetched_at.desc().nullslast(),
                URLContentSnapshot.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        expression = func.coalesce(latest_title, URL.url)

    order = expression.desc().nullslast() if sort_direction == "desc" else expression.asc().nullslast()
    stmt = stmt.order_by(order, URL.id.asc())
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
        .options(defer(LLMPageEvaluationRun.content_snapshot))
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


def _page_score_summary(session: Session, project_id: UUID) -> tuple[float, int]:
    """Return the sum and denominator for the same final score shown on each page row."""
    latest_html = _latest_evaluation_rows(project_id=project_id)
    latest_page_content = _latest_page_content_rows(project_id=project_id)
    usable_statuses = ["completed", "partial"]
    page_content_score = case(
        (latest_page_content.c.status.in_(usable_statuses), latest_page_content.c.final_score),
        else_=None,
    )
    html_score = case(
        (latest_html.c.status.in_(usable_statuses), latest_html.c.final_score),
        else_=None,
    )
    resolved_score = func.coalesce(page_content_score, html_score)
    score_sum, score_count = session.execute(
        select(
            func.coalesce(func.sum(resolved_score), 0),
            func.count(resolved_score),
        )
        .select_from(URL)
        .outerjoin(
            latest_page_content,
            and_(
                latest_page_content.c.url_id == URL.id,
                latest_page_content.c.evaluation_rank == 1,
            ),
        )
        .outerjoin(
            latest_html,
            and_(
                latest_html.c.url_id == URL.id,
                latest_html.c.evaluation_rank == 1,
            ),
        )
        .where(URL.project_id == project_id)
    ).one()
    return float(score_sum or 0), int(score_count or 0)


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


def _latest_page_content_rows(project_id: UUID):
    return (
        select(
            PageContentEvaluationRun.url_id.label("url_id"),
            PageContentEvaluationRun.status.label("status"),
            PageContentEvaluationRun.final_score.label("final_score"),
            func.row_number()
            .over(
                partition_by=PageContentEvaluationRun.url_id,
                order_by=(
                    PageContentEvaluationRun.started_at.desc(),
                    PageContentEvaluationRun.created_at.desc(),
                ),
            )
            .label("evaluation_rank"),
        )
        .where(PageContentEvaluationRun.project_id == project_id)
        .subquery()
    )


def _page_to_row_dto(
    page: URL,
    snapshot: URLContentSnapshot | None,
    latest_evaluation: LatestEvaluation | None,
    page_aggregate: PageContentEvaluationRun | None = None,
    recommendation_summary: tuple[int, str | None] | None = None,
) -> ReportPageRowDto:
    gaps = latest_evaluation.evaluation.gaps if latest_evaluation else []
    score = _resolved_page_score(latest_evaluation, page_aggregate)

    open_recommendations, highest_priority = recommendation_summary or (0, None)
    return ReportPageRowDto(
        page_id=str(page.id),
        url=page.url,
        title=snapshot.title if snapshot else None,
        h1=snapshot.h1 if snapshot else None,
        status=getattr(page.status, "value", str(page.status)),
        last_crawled=page.last_crawled,
        last_analyzed=(page_aggregate.finished_at if page_aggregate else (latest_evaluation.evaluation.finished_at if latest_evaluation else None)),
        score=score,
        stars=round(min(max(score / 20, 0), 5), 1) if score is not None else None,
        content_type=latest_evaluation.content_type.name if latest_evaluation and latest_evaluation.content_type else None,
        summary=latest_evaluation.evaluation.summary if latest_evaluation else None,
        gaps=[_redact_secret_text(gap) for gap in gaps if isinstance(gap, str)],
        score_status=_resolve_score_status(
            page=page,
            latest_evaluation=latest_evaluation,
            page_aggregate=page_aggregate,
        ),
        pdf_overview=_pdf_overview_dto(page_aggregate),
        page_content_evaluation=_page_content_evaluation_dto(page_aggregate),
        open_recommendation_count=open_recommendations,
        highest_recommendation_priority=highest_priority,
    )


def _recommendation_summary_by_page(
    session: Session,
    project_id: UUID,
    url_ids: Sequence[UUID] | None = None,
) -> dict[UUID, tuple[int, str | None]]:
    if url_ids is not None and not url_ids:
        return {}
    stmt = (
        select(RecommendationTask.url_id, RecommendationTask.priority)
        .where(RecommendationTask.project_id == project_id)
        .where(RecommendationTask.is_current.is_(True))
        .where(RecommendationTask.status == RecommendationStatus.OPEN)
    )
    if url_ids is not None:
        stmt = stmt.where(RecommendationTask.url_id.in_(url_ids))
    rows = session.execute(stmt).all()
    ranks = {RecommendationPriority.LOW: 1, RecommendationPriority.MEDIUM: 2, RecommendationPriority.HIGH: 3}
    result: dict[UUID, tuple[int, str | None]] = {}
    for page_id, priority in rows:
        count, current = result.get(page_id, (0, None))
        priority_value = getattr(priority, "value", str(priority))
        current_rank = ranks.get(RecommendationPriority(current), 0) if current else 0
        next_rank = ranks.get(priority, 0)
        result[page_id] = (count + 1, priority_value if next_rank > current_rank else current)
    return result


def _sort_page_rows(
    rows: list[ReportPageRowDto], sort_by: str, direction: str
) -> list[ReportPageRowDto]:
    priority_rank = {"high": 3, "medium": 2, "low": 1}
    def key(row: ReportPageRowDto) -> tuple[bool, object]:
        values: dict[str, object | None] = {
            "title": row.title or row.h1 or row.url,
            "url": row.url,
            "score": row.score,
            "score_status": row.score_status,
            "crawl_status": row.status,
            "content_type": row.content_type,
            "pdf_count": row.pdf_overview.pdf_count if row.pdf_overview else 0,
            "pdf_score": row.pdf_overview.overall_score if row.pdf_overview else None,
            "last_crawled": row.last_crawled,
            "last_analyzed": row.last_analyzed,
            "open_recommendations": row.open_recommendation_count,
            "highest_priority": priority_rank.get(row.highest_recommendation_priority or "", 0),
        }
        value = values[sort_by]
        if isinstance(value, str):
            value = value.casefold()
        return (value is None, value if value is not None else "")
    return sorted(rows, key=key, reverse=direction == "desc")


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
            .options(
                defer(PageContentEvaluationRun.prompt_template),
                defer(PageContentEvaluationRun.rendered_prompt),
                defer(PageContentEvaluationRun.raw_response),
            )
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


def _latest_pdf_snapshot(session: Session, pdf_document_id: UUID) -> PdfContentSnapshot | None:
    return session.scalar(
        select(PdfContentSnapshot)
        .where(PdfContentSnapshot.pdf_document_id == pdf_document_id)
        .order_by(
            PdfContentSnapshot.is_complete.desc(),
            PdfContentSnapshot.fetched_at.desc().nullslast(),
            PdfContentSnapshot.created_at.desc(),
        )
        .limit(1)
    )


def _pdf_source_page_dto(
    session: Session,
    source: PdfDocumentSource,
    url: URL,
) -> ReportPdfSourcePageDto:
    snapshot = session.scalar(
        select(URLContentSnapshot)
        .where(URLContentSnapshot.url_id == url.id)
        .order_by(
            URLContentSnapshot.fetched_at.desc().nullslast(),
            URLContentSnapshot.created_at.desc(),
        )
        .limit(1)
    )
    return ReportPdfSourcePageDto(
        page_id=str(source.source_page_id),
        url=url.url,
        title=(snapshot.h1 or snapshot.title) if snapshot else None,
        anchor_text=source.anchor_text,
    )


def _latest_pdf_evaluation(
    session: Session,
    pdf_document_id: UUID,
    snapshot_id: UUID | None,
) -> PdfLlmEvaluationRun | None:
    statement = select(PdfLlmEvaluationRun).where(
        PdfLlmEvaluationRun.pdf_document_id == pdf_document_id
    )
    if snapshot_id is not None:
        statement = statement.where(PdfLlmEvaluationRun.pdf_content_snapshot_id == snapshot_id)
    return session.scalar(
        statement.order_by(
            PdfLlmEvaluationRun.started_at.desc(),
            PdfLlmEvaluationRun.created_at.desc(),
        ).limit(1)
    )


def _pdf_evaluation_dto(
    document: PdfDocument,
    snapshot: PdfContentSnapshot | None,
    evaluation: PdfLlmEvaluationRun | None,
) -> ReportPdfEvaluationDto | None:
    if evaluation is None and snapshot is None and document.error is None:
        return None
    payload = evaluation.result_payload if evaluation is not None else {}
    return ReportPdfEvaluationDto(
        evaluation_run_id=str(evaluation.id) if evaluation else None,
        pdf_document_id=str(document.id),
        title=(snapshot.title or snapshot.file_name) if snapshot else None,
        url=(snapshot.final_url if snapshot and snapshot.final_url else document.pdf_url),
        status=evaluation.status if evaluation else getattr(document.status, "value", str(document.status)),
        score=evaluation.final_score if evaluation else None,
        summary=evaluation.executive_summary if evaluation else None,
        strengths=_safe_strings(payload.get("strongest_topics")),
        gaps=_safe_strings(evaluation.gaps) if evaluation else [],
        recommendations=_safe_objects(evaluation.recommendations) if evaluation else [],
        extraction_quality_issues=_safe_strings(payload.get("extraction_quality_issues")),
        input_tokens=evaluation.input_tokens if evaluation else 0,
        output_tokens=evaluation.output_tokens if evaluation else 0,
        total_tokens=evaluation.total_tokens if evaluation else 0,
        estimated_cost=evaluation.estimated_cost if evaluation else None,
        cost_currency=evaluation.cost_currency if evaluation else None,
        error_message=evaluation.error_message if evaluation else document.error,
    )


def _pdf_rows_for_documents(session: Session, documents: list[PdfDocument]) -> list[ReportPdfRowDto]:
    if not documents:
        return []
    document_ids = [document.id for document in documents]
    snapshots_by_document: dict[UUID, PdfContentSnapshot] = {}
    for snapshot_row in session.scalars(
        select(PdfContentSnapshot)
        .where(PdfContentSnapshot.pdf_document_id.in_(document_ids))
        .order_by(PdfContentSnapshot.pdf_document_id, PdfContentSnapshot.is_complete.desc(), PdfContentSnapshot.fetched_at.desc().nullslast(), PdfContentSnapshot.created_at.desc())
    ).all():
        snapshots_by_document.setdefault(snapshot_row.pdf_document_id, snapshot_row)
    evaluations_by_document: dict[UUID, PdfLlmEvaluationRun] = {}
    for evaluation in session.scalars(
        select(PdfLlmEvaluationRun)
        .where(PdfLlmEvaluationRun.pdf_document_id.in_(document_ids))
        .order_by(PdfLlmEvaluationRun.pdf_document_id, PdfLlmEvaluationRun.started_at.desc(), PdfLlmEvaluationRun.created_at.desc())
    ).all():
        document_snapshot = snapshots_by_document.get(evaluation.pdf_document_id)
        if evaluation.pdf_document_id not in evaluations_by_document and (document_snapshot is None or evaluation.pdf_content_snapshot_id == document_snapshot.id):
            evaluations_by_document[evaluation.pdf_document_id] = evaluation
    source_counts: dict[UUID, int] = {
        document_id: int(count)
        for document_id, count in session.execute(
        select(PdfDocumentSource.pdf_document_id, func.count(PdfDocumentSource.id))
        .where(PdfDocumentSource.pdf_document_id.in_(document_ids))
        .group_by(PdfDocumentSource.pdf_document_id)
    ).tuples().all()
    }
    return [_pdf_row_dto(document, snapshots_by_document.get(document.id), evaluations_by_document.get(document.id), int(source_counts.get(document.id, 0))) for document in documents]


def _pdf_row_dto(
    document: PdfDocument,
    snapshot: PdfContentSnapshot | None = None,
    evaluation: PdfLlmEvaluationRun | None = None,
    source_page_count: int = 0,
) -> ReportPdfRowDto:
    evaluation_status = evaluation.status if evaluation is not None else None
    if evaluation_status == "completed":
        score_status: ScoreStatus = "completed"
    elif evaluation_status == "partial":
        score_status = "partial"
    elif evaluation_status == "failed" or getattr(document.status, "value", document.status) == "failed":
        score_status = "failed"
    elif evaluation_status:
        score_status = "pending"
    else:
        score_status = "not_available" if snapshot is None else "pending"
    return ReportPdfRowDto(
        pdf_document_id=str(document.id),
        url=(snapshot.final_url if snapshot and snapshot.final_url else document.pdf_url),
        title=(snapshot.title or snapshot.file_name) if snapshot else None,
        file_name=snapshot.file_name if snapshot else None,
        document_status=getattr(document.status, "value", str(document.status)),
        score_status=score_status,
        score=float(evaluation.final_score) if evaluation and evaluation.final_score is not None else None,
        page_count=snapshot.page_count if snapshot else None,
        source_page_count=int(source_page_count),
        fetched_at=snapshot.fetched_at if snapshot else document.last_checked_at,
        extraction_complete=snapshot.is_complete if snapshot else False,
        has_ocr=bool(snapshot and (snapshot.pages_needing_ocr or snapshot.pages_ocr_processed)),
        error_message=evaluation.error_message if evaluation and evaluation.error_message else document.error,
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
            .where(PdfDocument.is_within_project_limit.is_(True))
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
    page_aggregate: PageContentEvaluationRun | None = None,
) -> ScoreStatus:
    if page_aggregate is not None:
        if page_aggregate.status == "completed":
            return "completed"
        if page_aggregate.status == "partial":
            return "partial"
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


def _resolved_page_score(
    latest_evaluation: LatestEvaluation | None,
    page_aggregate: PageContentEvaluationRun | None,
) -> float | None:
    if (
        page_aggregate is not None
        and page_aggregate.status in {"completed", "partial"}
        and page_aggregate.final_score is not None
    ):
        return float(page_aggregate.final_score)
    if (
        latest_evaluation is not None
        and latest_evaluation.evaluation.status in {"completed", "partial"}
        and latest_evaluation.evaluation.final_score is not None
    ):
        return float(latest_evaluation.evaluation.final_score)
    return None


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


def _score_provenance(
    row: ReportPageRowDto, criteria: list[ReportCriterionDetailDto]
) -> ReportScoreProvenanceDto:
    scored = [item for item in criteria if item.normalized_score is not None]
    average = round(sum(item.normalized_score or 0 for item in scored) / len(scored), 1) if scored else None
    if row.page_content_evaluation is not None:
        source = "html_pdf"
        explanation = "The overall score uses the latest completed HTML + linked PDF evaluation."
    elif row.score is not None:
        source = "html"
        explanation = "The overall score uses the latest completed HTML evaluation."
    else:
        source = "unavailable"
        explanation = "No usable completed evaluation is available for this page."
    return ReportScoreProvenanceDto(
        source=source, overall_score=row.score, criteria_score_average=average,
        scored_criteria_count=len(scored), total_criteria_count=len(criteria), explanation=explanation,
    )


def _page_actions(
    session: Session,
    project_id: UUID,
    url_id: UUID,
    criteria: list[ReportCriterionDetailDto],
    row: ReportPageRowDto,
    linked_pdfs: list[ReportPdfEvaluationDto],
    audit: ReportPageAuditDto | None,
) -> list[ReportActionDto]:
    actions: list[ReportActionDto] = []
    seen: set[tuple[str, str]] = set()
    def add(action: ReportActionDto) -> None:
        key = (action.source, action.problem.casefold())
        if key not in seen:
            seen.add(key)
            actions.append(action)
    for criterion in criteria:
        for index, recommendation in enumerate(criterion.recommendations):
            add(ReportActionDto(id=f"criterion:{criterion.criterion_code}:{index}", source="Criterion", title=criterion.criterion_name or criterion.criterion_code or "Criterion", problem=(criterion.gaps[0] if criterion.gaps else criterion.summary or "Criterion needs improvement"), recommendation=recommendation, priority="high" if (criterion.normalized_score or 100) < 50 else "medium", evidence_excerpt=criterion.summary, criterion_code=criterion.criterion_code))
        for index, gap in enumerate(criterion.gaps):
            add(ReportActionDto(id=f"criterion-gap:{criterion.criterion_code}:{index}", source="Criterion", title=criterion.criterion_name or criterion.criterion_code or "Criterion", problem=gap, recommendation=None, priority="high" if (criterion.normalized_score or 100) < 50 else "medium", evidence_excerpt=criterion.summary, criterion_code=criterion.criterion_code))
    if row.page_content_evaluation:
        for index, page_recommendation in enumerate(row.page_content_evaluation.recommendations):
            page_recommendation_data: dict[str, object] = page_recommendation if isinstance(page_recommendation, dict) else {}
            text: str = page_recommendation if isinstance(page_recommendation, str) else str(page_recommendation_data.get("recommendation", ""))
            reason: str | None = None if isinstance(page_recommendation, str) else str(page_recommendation_data.get("reason", ""))
            if text:
                add(ReportActionDto(id=f"page-evaluation:{index}", source="Page evaluation", title="Cross-content improvement", problem=reason or "HTML and linked PDF content can be improved together.", recommendation=text, priority="medium", evidence_excerpt=row.page_content_evaluation.summary))
    if audit:
        for signal in audit.signals:
            if signal.status in {"missing", "failed", "invalid"}:
                add(ReportActionDto(id=f"audit:{signal.signal_key}:{signal.instance_key}", source="Audit", title=signal.signal_key.replace("_", " ").title(), problem=signal.evidence_excerpt or f"Audit signal is {signal.status}.", recommendation=None, priority="medium", evidence_excerpt=signal.evidence_excerpt))
    for task in session.scalars(select(RecommendationTask).where(RecommendationTask.project_id == project_id).where(RecommendationTask.url_id == url_id).where(RecommendationTask.is_current.is_(True)).where(RecommendationTask.status == RecommendationStatus.OPEN)).all():
        add(ReportActionDto(id=f"task:{task.id}", source="Recommendation", title=task.category or "Open recommendation", problem=task.reason or task.description, recommendation=task.description, priority=getattr(task.priority, "value", str(task.priority)), evidence_excerpt=task.reason))
    priority_order = {"high": 0, "medium": 1, "low": 2}
    return sorted(actions, key=lambda action: priority_order.get(action.priority, 3))


def _strip_action_prefix(value: str) -> str:
    return re.sub(r"^\s*İçeriği güçlendir:\s*", "", value).strip()


def _redact_secret_text(value: str) -> str:
    redacted = re.sub(r"([?&]key=)[^&\s]+", r"\1[redacted]", value)
    redacted = re.sub(r"GEMINI_API_KEY=[^\\s]+", "GEMINI_API_KEY=[redacted]", redacted)
    return redacted
