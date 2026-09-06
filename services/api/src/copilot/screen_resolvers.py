"""Bounded, screen-scoped read-only data sets for Copilot answers.

The route hint from the frontend is never an authority source. Every project,
page, and PDF lookup is scoped through the conversation's project identifier.
The returned dictionaries never contain raw crawl content, provider responses,
prompts, or raw errors.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import case, distinct, func, select
from sqlalchemy.orm import Session

from packages.core.db.models.BenchmarkClusterProject import BenchmarkClusterProject
from packages.core.db.models.FormalReport import FormalReport
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.Project import Project
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.RecommendationTask import (
    RecommendationPriority,
    RecommendationStatus,
    RecommendationTask,
)
from packages.core.db.models.URL import URL
from packages.core.pipeline_runs import PipelineRunStatus
from packages.core.product_help.actions import (
    build_action,
    build_project_page_action,
    build_project_pdf_action,
)


MAX_SCREEN_ROWS = 3


def resolve_screen_data(
    session: Session,
    *,
    screen_context: dict[str, object],
    project_id: UUID | None,
    query: str,
    locale: str,
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    """Resolve at most one small data set appropriate to the active screen."""
    screen_type = str(screen_context.get("screen_type", "general"))

    if screen_type in {"dashboard", "projects"} and _is_score_question(query.casefold()):
        return _workspace_leaderboard(session, locale)
    if screen_type == "benchmarks" and _is_score_question(query.casefold()):
        return _benchmark_leaderboard(session, screen_context.get("screen_param"), locale)
    if project_id is None:
        return None, []

    if screen_type == "reports":
        return _reports_summary(session, project_id, locale)
    if screen_type == "history":
        return _history_summary(session, project_id, locale)
    if screen_type == "recommendations":
        return _recommendations_summary(session, project_id, locale)
    if screen_type == "geo_score":
        return _geo_score_summary(session, project_id, locale)
    if screen_type == "research_pdf":
        return _selected_pdf_summary(session, project_id, screen_context.get("screen_param"), locale)
    if _is_score_question(query.casefold()):
        return _project_score_data(session, project_id, screen_type, screen_context.get("screen_param"), locale)
    return None, []


def _is_score_question(text: str) -> bool:
    terms = (
        "score",
        "highest",
        "lowest",
        "best",
        "worst",
        "top ",
        "ranking",
        "rank",
        "leaderboard",
        "höchst",
        "niedrig",
        "beste",
        "schlechteste",
        "rangliste",
        "rang",
    )
    return any(term in text for term in terms)


def _workspace_leaderboard(
    session: Session, locale: str
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    latest_scores = _latest_completed_project_scores().subquery()
    rows = session.execute(
        select(Project.id, Project.name, Project.domain, latest_scores.c.final_score)
        .join(latest_scores, latest_scores.c.project_id == Project.id)
        .where(latest_scores.c.rank == 1, latest_scores.c.final_score.is_not(None))
        .order_by(latest_scores.c.final_score.desc(), Project.name.asc())
        .limit(MAX_SCREEN_ROWS)
    ).all()
    if not rows:
        return None, []
    leaderboard = [
        {
            "project_id": str(row.id),
            "project_name": row.name,
            "domain": row.domain,
            "score": _rounded_score(row.final_score),
        }
        for row in rows
    ]
    actions = [
        {
            "id": f"open_project_overview:{row.id}",
            "label": "Projektübersicht öffnen" if locale == "de" else "Open project overview",
            "href": f"/{locale}/projects/{row.id}/overview",
        }
        for row in rows[:1]
    ]
    return {"kind": "workspace_project_leaderboard", "leaderboard": leaderboard}, actions


def _benchmark_leaderboard(
    session: Session, screen_param: object | None, locale: str
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    cluster_id = _as_uuid(screen_param)
    if cluster_id is None:
        return None, []
    latest_scores = _latest_completed_project_scores().subquery()
    rows = session.execute(
        select(
            BenchmarkClusterProject.project_id,
            Project.name,
            BenchmarkClusterProject.role,
            latest_scores.c.final_score,
        )
        .join(Project, Project.id == BenchmarkClusterProject.project_id)
        .outerjoin(latest_scores, latest_scores.c.project_id == Project.id)
        .where(BenchmarkClusterProject.cluster_id == cluster_id)
        .where((latest_scores.c.rank == 1) | (latest_scores.c.rank.is_(None)))
        .order_by(latest_scores.c.final_score.desc().nullslast(), Project.name.asc())
        .limit(MAX_SCREEN_ROWS)
    ).all()
    if not rows:
        return None, []
    return (
        {
            "kind": "benchmark_leaderboard",
            "benchmark_id": str(cluster_id),
            "leaderboard": [
                {
                    "project_id": str(row.project_id),
                    "project_name": row.name,
                    "role": row.role,
                    "score": _rounded_score(row.final_score),
                }
                for row in rows
            ],
        },
        [],
    )


def _reports_summary(
    session: Session, project_id: UUID, locale: str
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    report = session.scalar(
        select(FormalReport)
        .where(FormalReport.project_id == project_id)
        .order_by(FormalReport.created_at.desc())
        .limit(1)
    )
    eligible_run = session.scalar(
        select(PipelineRun)
        .where(PipelineRun.project_id == project_id, PipelineRun.status == PipelineRunStatus.SUCCEEDED)
        .order_by(PipelineRun.completed_at.desc().nullslast(), PipelineRun.created_at.desc())
        .limit(1)
    )
    if report is None and eligible_run is None:
        return None, _project_action("open_reports", locale, project_id)
    return (
        {
            "kind": "reports_summary",
            "latest_report": _formal_report_reference(report),
            "eligible_source_run": _pipeline_run_reference(eligible_run),
        },
        _project_action("open_reports", locale, project_id),
    )


def _history_summary(
    session: Session, project_id: UUID, locale: str
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    latest = session.scalar(
        select(PipelineRun)
        .where(PipelineRun.project_id == project_id)
        .order_by(PipelineRun.created_at.desc())
        .limit(1)
    )
    latest_failed = session.scalar(
        select(PipelineRun)
        .where(PipelineRun.project_id == project_id, PipelineRun.status == PipelineRunStatus.FAILED)
        .order_by(PipelineRun.completed_at.desc().nullslast(), PipelineRun.created_at.desc())
        .limit(1)
    )
    if latest is None:
        return None, _project_action("open_history", locale, project_id)
    actions = _project_action("open_history", locale, project_id)
    actions.extend(_run_action(locale, project_id, latest))
    return (
        {
            "kind": "history_summary",
            "latest_run": _pipeline_run_reference(latest),
            "latest_failed_run": _failure_reference(latest_failed) if latest_failed else None,
        },
        actions,
    )


def _recommendations_summary(
    session: Session, project_id: UUID, locale: str
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    rows = session.execute(
        select(
            RecommendationTask.id,
            RecommendationTask.priority,
            RecommendationTask.description,
            RecommendationTask.url_id,
        )
        .where(
            RecommendationTask.project_id == project_id,
            RecommendationTask.is_current.is_(True),
            RecommendationTask.status == RecommendationStatus.OPEN,
        )
        .order_by(
            case(
                (RecommendationTask.priority == RecommendationPriority.HIGH, 3),
                (RecommendationTask.priority == RecommendationPriority.MEDIUM, 2),
                (RecommendationTask.priority == RecommendationPriority.LOW, 1),
                else_=0,
            ).desc(),
            RecommendationTask.updated_at.desc(),
        )
        .limit(MAX_SCREEN_ROWS)
    ).all()
    tasks = [
        {
            "recommendation_id": str(row.id),
            "priority": _enum_value(row.priority),
            "description": _short_text(row.description),
            "page_id": str(row.url_id),
        }
        for row in rows
    ]
    actions = _project_action("open_recommendations", locale, project_id)
    actions.extend(
        build_project_page_action(locale=locale, project_id=project_id, page_id=row.url_id)
        for row in rows[:1]
    )
    return {"kind": "recommendations_summary", "tasks": tasks, "open_count": len(tasks)}, actions


def _geo_score_summary(
    session: Session, project_id: UUID, locale: str
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    evaluation = _latest_project_evaluation(session, project_id)
    if evaluation is None:
        return None, _project_action("open_geo_score", locale, project_id)
    page_run_ids = _uuid_list(evaluation.page_evaluation_run_ids)
    html_run_ids = (
        list(
            session.scalars(
                select(PageContentEvaluationRun.html_evaluation_run_id).where(
                    PageContentEvaluationRun.id.in_(page_run_ids),
                    PageContentEvaluationRun.html_evaluation_run_id.is_not(None),
                )
            ).all()
        )
        if page_run_ids
        else []
    )
    criteria: list[dict[str, object]] = []
    if html_run_ids:
        rows = session.execute(
            select(
                LLMCriterion.code,
                LLMCriterion.name,
                func.avg(LLMStepResult.score / LLMStepResult.score_max * 100).label("score"),
                func.count(distinct(LLMStepRun.url_id)).label("page_count"),
            )
            .join(LLMStepRun, LLMStepRun.criterion_id == LLMCriterion.id)
            .join(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
            .where(
                LLMStepRun.project_id == project_id,
                LLMStepRun.page_evaluation_run_id.in_(html_run_ids),
                LLMStepResult.score.is_not(None),
                LLMStepResult.score_max > 0,
            )
            .group_by(LLMCriterion.code, LLMCriterion.name)
            .order_by(
                func.avg(LLMStepResult.score / LLMStepResult.score_max * 100).asc(),
                LLMCriterion.code.asc(),
            )
            .limit(MAX_SCREEN_ROWS)
        ).all()
        criteria = [
            {
                "code": row.code,
                "name": row.name or row.code,
                "score": _rounded_score(row.score),
                "page_count": int(row.page_count),
            }
            for row in rows
        ]
    return (
        {
            "kind": "geo_score_summary",
            "project_score": _rounded_score(evaluation.final_score),
            "weakest_criteria": criteria,
        },
        _project_action("open_geo_score", locale, project_id),
    )


def _selected_pdf_summary(
    session: Session, project_id: UUID, screen_param: object | None, locale: str
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    pdf_id = _as_uuid(screen_param)
    if pdf_id is None:
        return None, []
    document = session.scalar(
        select(PdfDocument).where(PdfDocument.id == pdf_id, PdfDocument.project_id == project_id)
    )
    if document is None:
        return None, []
    snapshot = session.scalar(
        select(PdfContentSnapshot)
        .where(PdfContentSnapshot.pdf_document_id == pdf_id)
        .order_by(
            PdfContentSnapshot.is_complete.desc(),
            PdfContentSnapshot.fetched_at.desc().nullslast(),
            PdfContentSnapshot.created_at.desc(),
        )
        .limit(1)
    )
    evaluation_query = select(PdfLlmEvaluationRun).where(
        PdfLlmEvaluationRun.project_id == project_id,
        PdfLlmEvaluationRun.pdf_document_id == pdf_id,
    )
    if snapshot is not None:
        evaluation_query = evaluation_query.where(
            PdfLlmEvaluationRun.pdf_content_snapshot_id == snapshot.id
        )
    evaluation = session.scalar(
        evaluation_query.order_by(
            PdfLlmEvaluationRun.started_at.desc(), PdfLlmEvaluationRun.created_at.desc()
        ).limit(1)
    )
    return (
        {
            "kind": "selected_pdf_summary",
            "pdf": {
                "pdf_id": str(pdf_id),
                "url": document.pdf_url[:500],
                "document_status": _enum_value(document.status),
                "evaluation_status": evaluation.status if evaluation else None,
                "score": _rounded_score(evaluation.final_score) if evaluation else None,
                "page_count": snapshot.page_count if snapshot else None,
                "extraction_complete": bool(snapshot and snapshot.is_complete),
                "ocr_required": bool(snapshot and snapshot.pages_needing_ocr),
                "ocr_processed": bool(snapshot and snapshot.pages_ocr_processed),
                "failure_code": _pdf_failure_code(document, evaluation),
                "gaps": _short_texts(evaluation.gaps if evaluation else []),
                "recommendations": _short_texts(evaluation.recommendations if evaluation else []),
            },
        },
        [build_project_pdf_action(locale=locale, project_id=project_id, pdf_id=pdf_id)],
    )


def _project_score_data(
    session: Session,
    project_id: UUID,
    screen_type: str,
    screen_param: object | None,
    locale: str,
) -> tuple[dict[str, object] | None, list[dict[str, str]]]:
    evaluation = _latest_project_evaluation(session, project_id)
    if evaluation is None:
        return None, []
    page_run_ids = _uuid_list(evaluation.page_evaluation_run_ids)
    current_score = _rounded_score(evaluation.final_score)
    if screen_type == "research_page":
        page_id = _as_uuid(screen_param)
        if page_id is None:
            return None, []
        page = session.execute(
            select(URL.url, PageContentEvaluationRun.final_score, PageContentEvaluationRun.status)
            .join(PageContentEvaluationRun, PageContentEvaluationRun.url_id == URL.id)
            .where(
                URL.id == page_id,
                URL.project_id == project_id,
                PageContentEvaluationRun.id.in_(page_run_ids),
            )
            .limit(1)
        ).one_or_none()
        if page is None:
            return None, []
        return (
            {
                "kind": "selected_page_score",
                "project_score": current_score,
                "page": {
                    "page_id": str(page_id),
                    "url": page.url[:500],
                    "score": _rounded_score(page.final_score),
                    "status": page.status,
                },
            },
            [build_project_page_action(locale=locale, project_id=project_id, page_id=page_id)],
        )
    page_rows = (
        list(
            session.execute(
                select(URL.id, URL.url, PageContentEvaluationRun.final_score)
                .join(PageContentEvaluationRun, PageContentEvaluationRun.url_id == URL.id)
                .where(
                    URL.project_id == project_id,
                    PageContentEvaluationRun.id.in_(page_run_ids),
                    PageContentEvaluationRun.final_score.is_not(None),
                )
                .order_by(PageContentEvaluationRun.final_score.desc(), URL.url.asc())
                .limit(MAX_SCREEN_ROWS)
            ).all()
        )
        if page_run_ids
        else []
    )
    return (
        {
            "kind": "project_score_summary",
            "project_score": current_score,
            "evaluation_id": str(evaluation.id),
            "top_pages": [
                {"page_id": str(row.id), "url": row.url[:500], "score": _rounded_score(row.final_score)}
                for row in page_rows
            ],
        },
        [build_project_page_action(locale=locale, project_id=project_id, page_id=row.id) for row in page_rows[:1]],
    )


def _latest_project_evaluation(session: Session, project_id: UUID) -> ProjectContentEvaluationRun | None:
    return session.scalar(
        select(ProjectContentEvaluationRun)
        .where(
            ProjectContentEvaluationRun.project_id == project_id,
            ProjectContentEvaluationRun.status == "completed",
        )
        .order_by(
            ProjectContentEvaluationRun.finished_at.desc().nullslast(),
            ProjectContentEvaluationRun.created_at.desc(),
        )
        .limit(1)
    )


def _latest_completed_project_scores():
    return select(
        ProjectContentEvaluationRun.project_id,
        ProjectContentEvaluationRun.final_score,
        func.row_number()
        .over(
            partition_by=ProjectContentEvaluationRun.project_id,
            order_by=(
                ProjectContentEvaluationRun.finished_at.desc().nullslast(),
                ProjectContentEvaluationRun.created_at.desc(),
            ),
        )
        .label("rank"),
    ).where(ProjectContentEvaluationRun.status == "completed")


def _formal_report_reference(report: FormalReport | None) -> dict[str, object] | None:
    if report is None:
        return None
    return {
        "report_id": str(report.id),
        "status": _enum_value(report.status),
        "language": _enum_value(report.language),
        "created_at": report.created_at.isoformat(),
        "generated_at": report.generated_at.isoformat() if report.generated_at else None,
        "pdf_ready": bool(
            _enum_value(report.status) == "completed" and (report.pdf_sha256 or report.file_name)
        ),
    }


def _pipeline_run_reference(run: PipelineRun | None) -> dict[str, object] | None:
    if run is None:
        return None
    return {
        "run_id": str(run.id),
        "pipeline": run.pipeline_name,
        "status": _enum_value(run.status),
        "stage": run.current_stage,
        "created_at": run.created_at.isoformat(),
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
        "urls_processed": int(run.urls_processed),
        "pdfs_parsed": int(run.pdfs_parsed),
        "retry_available": bool(run.status == PipelineRunStatus.FAILED and run.retryable),
    }


def _failure_reference(run: PipelineRun) -> dict[str, object]:
    reference = _pipeline_run_reference(run) or {}
    reference["failure_code"] = run.failure_code or run.error_type or "analysis_failed"
    return reference


def _run_action(locale: str, project_id: UUID, run: PipelineRun) -> list[dict[str, str]]:
    return [
        {
            "id": f"open_analysis:{run.id}",
            "label": "Analyse öffnen" if locale == "de" else "Open analysis",
            "href": f"/{locale}/projects/{project_id}/analysis/{run.id}",
        }
    ]


def _project_action(action_id: str, locale: str, project_id: UUID) -> list[dict[str, str]]:
    action = build_action(action_id, locale=locale, project_id=project_id)
    return [action] if action else []


def _pdf_failure_code(document: PdfDocument, evaluation: PdfLlmEvaluationRun | None) -> str | None:
    if evaluation and evaluation.status == "failed":
        return "pdf_evaluation_failed"
    if _enum_value(document.status) == "failed":
        return "pdf_processing_failed"
    return None


def _short_texts(values: object) -> list[str]:
    if not isinstance(values, list):
        return []
    result: list[str] = []
    for value in values:
        text: str | None = None
        if isinstance(value, str):
            text = value
        elif isinstance(value, dict):
            for key in ("recommendation", "description", "title"):
                candidate = value.get(key)
                if isinstance(candidate, str):
                    text = candidate
                    break
        if text:
            result.append(_short_text(text))
        if len(result) == MAX_SCREEN_ROWS:
            break
    return result


def _short_text(value: str) -> str:
    return " ".join(value.split())[:240]


def _rounded_score(value: object) -> float | None:
    if value is None:
        return None
    try:
        return round(float(str(value)), 1)
    except (TypeError, ValueError):
        return None


def _enum_value(value: object) -> str:
    return str(getattr(value, "value", value))


def _uuid_list(values: list[str]) -> list[UUID]:
    return [item for value in values if (item := _as_uuid(value))]


def _as_uuid(value: object | None) -> UUID | None:
    try:
        return UUID(str(value))
    except (TypeError, ValueError, AttributeError):
        return None
