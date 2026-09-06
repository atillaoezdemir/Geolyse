"""Bounded, read-only project resolvers used by Copilot prompts and navigation cards."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.core.db.models.FormalReport import FormalReport
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.RecommendationTask import RecommendationStatus, RecommendationTask
from packages.core.db.models.URL import URL
from packages.core.product_help.actions import build_project_page_action, build_project_pdf_action


MAX_RESOLVERS_PER_MESSAGE = 2
MAX_ROWS_PER_RESOLVER = 5


def resolve_project_details(
    session: Session,
    *,
    project_id: UUID,
    query: str,
    locale: str,
) -> tuple[dict[str, object], list[dict[str, str]]]:
    """Return at most two compact result sets and project-scoped navigation cards."""
    query_lower = query.casefold()
    resolver_names = _matched_resolvers(query_lower)[:MAX_RESOLVERS_PER_MESSAGE]
    details: dict[str, object] = {}
    actions: list[dict[str, str]] = []

    for resolver_name in resolver_names:
        if resolver_name == "score_history":
            details[resolver_name] = _score_history(session, project_id)
        elif resolver_name == "recommendations":
            details[resolver_name], resolver_actions = _recommendations(session, project_id, locale)
            actions.extend(resolver_actions)
        elif resolver_name == "pages":
            details[resolver_name], resolver_actions = _pages(session, project_id, locale)
            actions.extend(resolver_actions)
        elif resolver_name == "pdfs":
            details[resolver_name], resolver_actions = _pdfs(session, project_id, locale)
            actions.extend(resolver_actions)
        elif resolver_name == "pipeline_history":
            details[resolver_name] = _pipeline_history(session, project_id)
        elif resolver_name == "formal_reports":
            details[resolver_name] = _formal_reports(session, project_id)

    return details, _unique_actions(actions)


def _matched_resolvers(query: str) -> list[str]:
    matches: list[str] = []
    rules = (
        ("score_history", ("score", "trend", "history", "verlauf")),
        ("recommendations", ("recommendation", "task", "empfehlung", "aufgabe")),
        ("pages", ("page", "seite", "url", "website")),
        ("pdfs", ("pdf", "document", "dokument")),
        ("pipeline_history", ("pipeline", "analysis run", "analyseverlauf", "lauf")),
        ("formal_reports", ("formal report", "formal report", "formeller bericht", "bericht")),
    )
    for resolver_name, keywords in rules:
        if any(keyword in query for keyword in keywords):
            matches.append(resolver_name)
    return matches


def _score_history(session: Session, project_id: UUID) -> list[dict[str, object]]:
    rows = session.execute(
        select(
            ProjectContentEvaluationRun.id,
            ProjectContentEvaluationRun.final_score,
            ProjectContentEvaluationRun.finished_at,
        )
        .where(
            ProjectContentEvaluationRun.project_id == project_id,
            ProjectContentEvaluationRun.status == "completed",
        )
        .order_by(ProjectContentEvaluationRun.finished_at.desc().nullslast())
        .limit(MAX_ROWS_PER_RESOLVER)
    ).all()
    return [
        {
            "evaluation_id": str(row.id),
            "score": float(row.final_score) if row.final_score is not None else None,
            "finished_at": row.finished_at.isoformat() if row.finished_at else None,
        }
        for row in rows
    ]


def _recommendations(
    session: Session, project_id: UUID, locale: str
) -> tuple[list[dict[str, object]], list[dict[str, str]]]:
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
        .order_by(RecommendationTask.updated_at.desc())
        .limit(MAX_ROWS_PER_RESOLVER)
    ).all()
    return (
        [
            {
                "recommendation_id": str(row.id),
                "priority": row.priority.value,
                "description": row.description[:240],
                "page_id": str(row.url_id),
            }
            for row in rows
        ],
        [
            build_project_page_action(locale=locale, project_id=project_id, page_id=row.url_id)
            for row in rows[:2]
        ],
    )


def _pages(
    session: Session, project_id: UUID, locale: str
) -> tuple[list[dict[str, object]], list[dict[str, str]]]:
    rows = session.execute(
        select(URL.id, URL.url, URL.status, URL.last_crawled)
        .where(URL.project_id == project_id)
        .order_by(URL.updated_at.desc())
        .limit(MAX_ROWS_PER_RESOLVER)
    ).all()
    return (
        [
            {
                "page_id": str(row.id),
                "url": row.url[:500],
                "status": row.status.value,
                "last_crawled": row.last_crawled.isoformat() if row.last_crawled else None,
            }
            for row in rows
        ],
        [
            build_project_page_action(locale=locale, project_id=project_id, page_id=row.id)
            for row in rows[:2]
        ],
    )


def _pdfs(
    session: Session, project_id: UUID, locale: str
) -> tuple[list[dict[str, object]], list[dict[str, str]]]:
    rows = session.execute(
        select(PdfDocument.id, PdfDocument.pdf_url, PdfDocument.status, PdfDocument.last_checked_at)
        .where(PdfDocument.project_id == project_id)
        .order_by(PdfDocument.updated_at.desc())
        .limit(MAX_ROWS_PER_RESOLVER)
    ).all()
    return (
        [
            {
                "pdf_id": str(row.id),
                "url": row.pdf_url[:500],
                "status": row.status.value,
                "last_checked_at": row.last_checked_at.isoformat() if row.last_checked_at else None,
            }
            for row in rows
        ],
        [
            build_project_pdf_action(locale=locale, project_id=project_id, pdf_id=row.id)
            for row in rows[:2]
        ],
    )


def _pipeline_history(session: Session, project_id: UUID) -> list[dict[str, object]]:
    rows = session.execute(
        select(PipelineRun.id, PipelineRun.pipeline_name, PipelineRun.status, PipelineRun.created_at)
        .where(PipelineRun.project_id == project_id)
        .order_by(PipelineRun.created_at.desc())
        .limit(MAX_ROWS_PER_RESOLVER)
    ).all()
    return [
        {
            "run_id": str(row.id),
            "pipeline": row.pipeline_name,
            "status": row.status.value,
            "created_at": row.created_at.isoformat(),
        }
        for row in rows
    ]


def _formal_reports(session: Session, project_id: UUID) -> list[dict[str, object]]:
    rows = session.execute(
        select(FormalReport.id, FormalReport.language, FormalReport.status, FormalReport.generated_at)
        .where(FormalReport.project_id == project_id)
        .order_by(FormalReport.created_at.desc())
        .limit(MAX_ROWS_PER_RESOLVER)
    ).all()
    return [
        {
            "report_id": str(row.id),
            "language": row.language.value,
            "status": row.status.value,
            "generated_at": row.generated_at.isoformat() if row.generated_at else None,
        }
        for row in rows
    ]


def _unique_actions(actions: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[str] = set()
    unique_actions: list[dict[str, str]] = []
    for action in actions:
        if action["id"] not in seen:
            unique_actions.append(action)
            seen.add(action["id"])
    return unique_actions
