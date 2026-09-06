from __future__ import annotations

import re
import secrets
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from typing import Any
from urllib.parse import urlencode
from uuid import UUID

from sqlalchemy import case, func, select

from infra.db.session import get_session
from packages.core.copilot_retention import purge_expired_copilot_conversations
from packages.core.db.models.CopilotConversation import CopilotConversation
from packages.core.db.models.CopilotMessage import CopilotMessage, CopilotMessageRole
from packages.core.db.models.CopilotPendingAction import CopilotActionStatus, CopilotPendingAction
from packages.core.db.models.BenchmarkCluster import BenchmarkCluster
from packages.core.db.models.FormalReport import FormalReport, FormalReportLanguage
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.ProjectUrlScopeRule import ProjectUrlScopeRule, ProjectUrlScopeRuleType
from packages.core.db.models.Project import ProjectStatus
from packages.core.db.models.RecommendationTask import RecommendationStatus, RecommendationTask
from packages.core.db.models.URL import URL
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import _normalize_url_for_storage
from services.api.src.copilot.actions import action_definition, build_action_preview
from packages.core.product_help.actions import build_action
from packages.core.product_help.loader import load_help_articles
from packages.core.product_help.prompts import build_copilot_prompt
from packages.core.product_help.selector import select_articles
from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.copilot.config import CopilotSettings
from services.api.src.copilot.provider import CopilotGeneration, CopilotProviderError, GeminiCopilotProvider
from services.api.src.copilot.resolvers import resolve_project_details
from services.api.src.copilot.screen_resolvers import resolve_screen_data
from services.api.src.copilot.schemas import (
    CopilotActionPreviewDto, CopilotActionResultDto, CopilotConversationDetailDto, CopilotConversationDto,
    CopilotMessageDto, CopilotPendingActionDto, CopilotSourceDto,
    CopilotNavigationActionDto, CopilotPageContextDto,
)
from services.api.src.pipelines.schemas import PipelineRunCreateRequestDto
from services.api.src.pipelines.services import cancel_pipeline_run, retry_pipeline_run, trigger_pipeline_run
from services.api.src.project.schemas import ProjectUpdateDto, ProjectUrlScopeAddDto
from services.api.src.project.services import (
    add_project_url_scope_url,
    exclude_project_url,
    restore_project_url_exclusion,
    update_project,
)
from services.api.src.benchmarks.services import add_benchmark_member, remove_benchmark_member
from services.api.src.reports.formal_services import create_formal_report
from services.api.src.tasks.schemas import RecommendationTaskUpdateDto
from services.api.src.tasks.services import trigger_page_analysis, update_recommendation_task


class CopilotNotFoundError(LookupError):
    pass


class CopilotActionError(ValueError):
    pass


_SCREEN_TITLES: dict[str, tuple[str, str]] = {
    "general": ("General GEOlyse help", "Allgemeine GEOlyse-Hilfe"),
    "dashboard": ("Dashboard", "Dashboard"),
    "projects": ("Projects", "Projekte"),
    "benchmarks": ("Benchmarks", "Benchmarks"),
    "overview": ("Project overview", "Projektübersicht"),
    "geo_score": ("GEO score", "GEO-Score"),
    "recommendations": ("Recommendations", "Empfehlungen"),
    "research_overview": ("Research", "Recherche"),
    "research_page": ("Page audit", "Seitenaudit"),
    "research_pdf": ("PDF audit", "PDF-Audit"),
    "keywords": ("Keywords and AI visibility", "Keywords und KI-Sichtbarkeit"),
    "ai_engines": ("AI engines", "KI-Modelle"),
    "geo_insights": ("GEO insights", "GEO-Insights"),
    "history": ("Analysis history", "Analyseverlauf"),
    "reports": ("Reports", "Berichte"),
    "settings": ("Project settings", "Projekteinstellungen"),
}


@lru_cache(maxsize=1)
def help_catalog() -> dict[str, dict[str, Any]]:
    return load_help_articles()


def validate_help_catalog() -> None:
    help_catalog()


def create_conversation(admin_user_id: UUID, project_id: UUID | None, locale: str) -> CopilotConversationDto:
    _ensure_project(project_id)
    settings = CopilotSettings.from_env()
    now = _now()
    with get_session() as session:
        conversation = CopilotConversation(
            admin_user_id=admin_user_id,
            project_id=project_id,
            locale=_normalize_locale(locale),
            expires_at=now + timedelta(days=settings.retention_days),
            created_by=admin_user_id,
            updated_by=admin_user_id,
        )
        session.add(conversation)
        session.flush()
        return _conversation_dto(conversation)


def list_conversations(admin_user_id: UUID, limit: int = 50) -> list[CopilotConversationDto]:
    with get_session() as session:
        rows = session.scalars(
            select(CopilotConversation)
            .where(CopilotConversation.admin_user_id == admin_user_id)
            .where(CopilotConversation.expires_at > _now())
            .where(CopilotConversation.last_message_at.is_not(None))
            .order_by(CopilotConversation.last_message_at.desc(), CopilotConversation.created_at.desc())
            .limit(limit)
        ).all()
        return [_conversation_dto(row) for row in rows]


def get_conversation(admin_user_id: UUID, conversation_id: UUID) -> CopilotConversationDetailDto:
    with get_session() as session:
        conversation = _get_owned_conversation(session, admin_user_id, conversation_id)
        messages = session.scalars(
            select(CopilotMessage).where(CopilotMessage.conversation_id == conversation.id).order_by(CopilotMessage.created_at)
        ).all()
        pending_actions = {
            str(action.id): action
            for action in session.scalars(
                select(CopilotPendingAction).where(CopilotPendingAction.conversation_id == conversation.id)
            ).all()
        }
        return CopilotConversationDetailDto(
            **_conversation_dto(conversation).dict(),
            messages=[
                _message_dto(
                    message,
                    pending_action=pending_actions.get(
                        str((message.action_metadata or {}).get("pending_action_id"))
                    ),
                )
                for message in messages
            ],
        )


def delete_conversation(admin_user_id: UUID, conversation_id: UUID) -> None:
    with get_session() as session:
        conversation = _get_owned_conversation(session, admin_user_id, conversation_id)
        session.delete(conversation)
        session.flush()


def update_conversation_summary(
    admin_user_id: UUID, conversation_id: UUID, summary: str
) -> CopilotConversationDto:
    clean_summary = summary.strip()
    if not clean_summary:
        raise CopilotActionError("Conversation title cannot be empty")
    with get_session() as session:
        conversation = _get_owned_conversation(session, admin_user_id, conversation_id)
        _assert_not_expired(conversation)
        conversation.summary = clean_summary[:120]
        session.flush()
        return _conversation_dto(conversation)


def _generate_conversation_title(query: str, articles: list[Any]) -> str:
    cleaned = " ".join(query.strip().split())
    if not cleaned:
        if articles and getattr(articles[0], "metadata", None) and getattr(articles[0].metadata, "title", None):
            return str(articles[0].metadata.title)[:60]
        return "New Chat"

    if len(cleaned) <= 50:
        return cleaned

    for sep in [". ", "? ", "! "]:
        if sep in cleaned[:60]:
            sentence = cleaned[:cleaned.index(sep) + 1].strip()
            if len(sentence) >= 5:
                return sentence

    truncated = cleaned[:48].rsplit(" ", 1)[0].strip()
    return f"{truncated}…"


def post_message(
    admin_user_id: UUID,
    conversation_id: UUID,
    content: str,
    provider: GeminiCopilotProvider | None = None,
    page_context: CopilotPageContextDto | None = None,
) -> CopilotMessageDto:
    settings = CopilotSettings.from_env()
    if not settings.enabled:
        raise CopilotActionError("Copilot is disabled")
    content = content.strip()
    if not content or len(content) > settings.max_message_chars:
        raise CopilotActionError("Message is invalid or exceeds the allowed length")
    with get_session() as session:
        conversation = _get_owned_conversation(session, admin_user_id, conversation_id)
        _assert_not_expired(conversation)
        screen_context = _normalize_page_context(page_context, conversation.locale)
        user_message = CopilotMessage(
            conversation_id=conversation.id, role=CopilotMessageRole.USER, content=content,
            source_metadata={}, action_metadata={}, created_by=admin_user_id, updated_by=admin_user_id,
        )
        session.add(user_message)
        session.flush()
        project_context = _project_brief(session, conversation.project_id) if conversation.project_id else None
        if project_context is not None:
            project = project_context.get("project")
            if isinstance(project, dict) and isinstance(project.get("name"), str):
                screen_context["project_name"] = project["name"]
        detail_actions: list[dict[str, str]] = []
        if conversation.project_id is not None and project_context is not None:
            details, detail_actions = resolve_project_details(
                session,
                project_id=conversation.project_id,
                query=content,
                locale=conversation.locale,
            )
            if details:
                project_context["details"] = details
        screen_data, screen_actions = resolve_screen_data(
            session,
            screen_context=screen_context,
            project_id=conversation.project_id,
            query=content,
            locale=conversation.locale,
        )
        if screen_data is not None:
            screen_context["data"] = screen_data
        provider_instance = provider or GeminiCopilotProvider()
        articles = _select_help_articles(
            content, conversation.locale, bool(conversation.project_id), provider_instance
        )
        navigation_actions = _merge_actions(
            _navigation_actions(articles, conversation.locale, conversation.project_id),
            _context_navigation_actions(session, conversation, content, screen_context),
            detail_actions,
            screen_actions,
        )
        if _is_dashboard_customization_request(content.casefold()):
            navigation_actions = [
                action for action in navigation_actions if action["id"] != "open_dashboard"
            ]
        pending = _offer_action_if_requested(session, conversation, admin_user_id, content)
        if pending is not None:
            session.add(pending)
            session.flush()
        sources = [CopilotSourceDto(type="help_article", id=article.id, title=article.metadata.title) for article in articles]
        if screen_data is not None:
            sources.append(
                CopilotSourceDto(
                    type="project_data",
                    title="Aktuelle Bildschirmdaten" if conversation.locale == "de" else "Current screen data",
                )
            )
        if project_context is not None:
            sources.append(CopilotSourceDto(type="project_data", title="Current project summary"))
        contextual_response = _contextual_response(content, conversation.locale, screen_context)
        if contextual_response is None:
            contextual_response = _screen_data_response(content, conversation.locale, screen_context)
        if contextual_response is not None:
            response_text, generation = contextual_response, None
        else:
            response_text, generation = _generate_answer(
                content=content,
                locale=conversation.locale,
                articles=articles,
                project_context=project_context,
                page_context=screen_context,
                provider=provider_instance,
                settings=settings,
            )
        now = _now()
        conversation.last_message_at = now
        conversation.expires_at = now + timedelta(days=settings.retention_days)
        if not conversation.summary:
            conversation.summary = _generate_conversation_title(content, articles)
        suggested_prompts = _suggested_prompts(articles)
        assistant = CopilotMessage(
            conversation_id=conversation.id,
            role=CopilotMessageRole.ASSISTANT,
            content=response_text,
            source_metadata={"sources": [source.dict(exclude_none=True) for source in sources]},
            action_metadata={
                "actions": navigation_actions,
                "pending_action_id": str(pending.id) if pending else None,
                "suggested_prompts": suggested_prompts,
            },
            model=generation.model if generation else None,
            input_tokens=generation.input_tokens if generation else 0,
            output_tokens=generation.output_tokens if generation else 0,
            total_tokens=generation.total_tokens if generation else 0,
            estimated_cost=generation.estimated_cost if generation else None,
            cost_currency=generation.cost_currency if generation else None,
            created_by=admin_user_id,
            updated_by=admin_user_id,
        )
        session.add(assistant)
        session.flush()
        return _message_dto(
            assistant,
            pending_action=pending,
            sources=sources,
            actions=navigation_actions,
            suggested_prompts=suggested_prompts,
        )


def confirm_action(admin_user_id: UUID, action_id: UUID, confirmation_token: str) -> CopilotActionResultDto:
    with get_session() as session:
        action = session.scalar(
            select(CopilotPendingAction).where(
                CopilotPendingAction.id == action_id, CopilotPendingAction.admin_user_id == admin_user_id
            ).with_for_update()
        )
        if action is None:
            raise CopilotNotFoundError("Pending action not found")
        if action.confirmation_token != confirmation_token:
            raise CopilotActionError("Invalid confirmation token")
        _assert_action_offer(action)
        action.status = CopilotActionStatus.CONFIRMED
        session.flush()
    try:
        result = _execute_action(action)
    except Exception as exc:
        with get_session() as session:
            stored = session.get(CopilotPendingAction, action_id)
            if stored is not None:
                stored.status = CopilotActionStatus.FAILED
                stored.result_summary = {"error": _safe_error(exc)}
        raise CopilotActionError(_safe_error(exc)) from exc
    with get_session() as session:
        stored = session.get(CopilotPendingAction, action_id)
        if stored is None:
            raise CopilotNotFoundError("Pending action not found")
        stored.status = CopilotActionStatus.SUCCEEDED
        stored.result_summary = result
    return CopilotActionResultDto(action_id=action_id, status=CopilotActionStatus.SUCCEEDED.value, result=result)


def cancel_action(admin_user_id: UUID, action_id: UUID) -> CopilotActionResultDto:
    with get_session() as session:
        action = session.scalar(select(CopilotPendingAction).where(CopilotPendingAction.id == action_id, CopilotPendingAction.admin_user_id == admin_user_id).with_for_update())
        if action is None:
            raise CopilotNotFoundError("Pending action not found")
        _assert_action_offer(action)
        action.status = CopilotActionStatus.CANCELLED
        return CopilotActionResultDto(action_id=action.id, status=action.status.value)


def purge_expired_conversations() -> int:
    return purge_expired_copilot_conversations()


def _generate_answer(
    *,
    content: str,
    locale: str,
    articles: list[Any],
    project_context: dict[str, object] | None,
    page_context: dict[str, object],
    provider: GeminiCopilotProvider,
    settings: CopilotSettings,
) -> tuple[str, CopilotGeneration | None]:
    if not provider.configured:
        return _deterministic_answer(articles, project_context), None
    try:
        prompt = build_copilot_prompt(
            query=content,
            locale=locale,
            articles=articles,
            project_context=project_context,
            page_context=page_context,
        )
        generation = provider.generate(_trim_prompt(prompt, settings.max_context_tokens), settings.max_output_tokens)
        return generation.text, generation
    except CopilotProviderError:
        return _deterministic_answer(articles, project_context), None


def _deterministic_answer(articles: list[Any], project_context: dict[str, object] | None) -> str:
    if articles:
        first = articles[0].body.split("## Steps", 1)[0].replace("## Short answer", "").strip()
        return first
    if project_context:
        return "The current project summary is available below. Open the relevant project section for details."
    return "I could not find a matching help topic. Try asking about projects, analyses, scores, recommendations, or reports."


def _select_help_articles(
    content: str,
    locale: str,
    project_context: bool,
    provider: GeminiCopilotProvider,
) -> list[Any]:
    catalog = help_catalog()
    articles = catalog.get(locale) or catalog.get("en") or {}
    context = "projects" if project_context else "global"
    selected = select_articles(articles, content, context=context)
    if selected:
        return selected
    selected_ids = provider.select_article_ids(content, list(articles), context)
    selected = [articles[article_id] for article_id in selected_ids if article_id in articles]
    if selected:
        return selected[:3]
    # Never answer an unmatched question with an arbitrary first catalog article. In the
    # no-model mode this is the normal outcome for a question outside the curated handbook.
    return []


def _project_brief(session: Any, project_id: UUID | None) -> dict[str, object] | None:
    if project_id is None:
        return None
    project = ProjectRepository.find_by_id(session, project_id)
    if project is None:
        raise CopilotNotFoundError("Project not found")
    latest_run = session.scalar(
        select(PipelineRun)
        .where(PipelineRun.project_id == project_id)
        .order_by(PipelineRun.created_at.desc())
        .limit(1)
    )
    open_count, high_count = session.execute(
        select(
            func.count(RecommendationTask.id),
            func.sum(case((RecommendationTask.priority == "high", 1), else_=0)),
        )
        .where(RecommendationTask.project_id == project_id, RecommendationTask.is_current.is_(True), RecommendationTask.status == RecommendationStatus.OPEN)
    ).one()
    url_count = session.scalar(select(func.count()).select_from(URL).where(URL.project_id == project_id)) or 0
    pdf_count = session.scalar(
        select(func.count())
        .select_from(PdfDocumentSource)
        .join(URL, PdfDocumentSource.source_page_id == URL.id)
        .where(URL.project_id == project_id)
    ) or 0
    score_rows = session.execute(
        select(ProjectContentEvaluationRun.final_score)
        .where(
            ProjectContentEvaluationRun.project_id == project_id,
            ProjectContentEvaluationRun.status == "completed",
        )
        .order_by(ProjectContentEvaluationRun.finished_at.desc().nullslast())
        .limit(2)
    ).scalars().all()
    recent_recommendations = session.execute(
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
                (RecommendationTask.priority == "high", 3),
                (RecommendationTask.priority == "medium", 2),
                else_=1,
            ).desc(),
            RecommendationTask.updated_at.desc(),
        )
        .limit(5)
    ).all()
    report_count = session.scalar(
        select(func.count()).select_from(FormalReport).where(FormalReport.project_id == project_id)
    ) or 0
    return {
        "project": {"id": str(project.id), "name": project.name, "domain": project.domain, "status": project.status.value},
        "latest_run": {"id": str(latest_run.id), "status": latest_run.status.value, "stage": latest_run.current_stage} if latest_run else None,
        "score": {
            "current": float(score_rows[0]) if score_rows and score_rows[0] is not None else None,
            "previous": float(score_rows[1]) if len(score_rows) > 1 and score_rows[1] is not None else None,
        },
        "recommendations": {
            "open": int(open_count or 0),
            "high_priority": int(high_count or 0),
            "top": [
                {
                    "id": str(row.id),
                    "priority": row.priority.value,
                    "description": row.description[:240],
                    "page_id": str(row.url_id),
                }
                for row in recent_recommendations
            ],
        },
        "counts": {"urls": int(url_count), "pdf_sources": int(pdf_count), "formal_reports": int(report_count)},
    }


def _navigation_actions(articles: list[Any], locale: str, project_id: UUID | None) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    for article in articles:
        for action_id in article.metadata.actions:
            action = build_action(action_id, locale=locale, project_id=project_id)
            if action and action not in result:
                result.append(action)
    return result


def _merge_actions(*action_groups: list[dict[str, str]]) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    seen: set[str] = set()
    for actions in action_groups:
        for action in actions:
            if action["id"] not in seen:
                result.append(action)
                seen.add(action["id"])
    return result


def _suggested_prompts(articles: list[Any]) -> list[str]:
    return [prompt for article in articles for prompt in article.metadata.suggested_prompts][:3]


def _context_navigation_actions(
    session: Any,
    conversation: CopilotConversation,
    content: str,
    screen_context: dict[str, object],
) -> list[dict[str, str]]:
    """Create only allowlisted, context-aware navigation links."""
    text = content.casefold()
    actions: list[dict[str, str]] = []
    if _is_dashboard_customization_request(text):
        actions.append(
            {
                "id": "open_dashboard_customizer",
                "label": "Dashboard anpassen" if conversation.locale == "de" else "Customize dashboard",
                "href": f"/{conversation.locale}/dashboard?customize=1",
            }
        )
    if any(phrase in text for phrase in ("create project", "new project", "neues projekt", "projekt erstellen")):
        query: dict[str, str] = {"copilot": "1"}
        website_url = _first_http_url(content)
        if website_url:
            query["website_url"] = website_url
        actions.append(
            {
                "id": "open_create_project_prefilled",
                "label": "Prepare project form",
                "href": f"/{conversation.locale}/projects/new?{urlencode(query)}",
            }
        )
    if conversation.project_id and "benchmark" in text and any(
        phrase in text for phrase in ("create", "new", "erstellen", "neu")
    ):
        actions.append(
            {
                "id": "open_create_benchmark_prefilled",
                "label": "Prepare benchmark form",
                "href": f"/{conversation.locale}/benchmarks/new?{urlencode({'copilot': '1', 'mode': 'custom', 'primary_project_id': str(conversation.project_id)})}",
            }
        )
    cluster = _resolve_named_benchmark(session, content)
    if cluster and any(phrase in text for phrase in ("edit", "settings", "change", "bearbeiten", "einstellungen")):
        actions.append(
            {
                "id": f"open_benchmark_settings:{cluster.id}",
                "label": "Open benchmark settings",
                "href": f"/{conversation.locale}/benchmarks/{cluster.id}/settings",
            }
        )
    return actions


def _normalize_page_context(
    page_context: CopilotPageContextDto | None, locale: str
) -> dict[str, object]:
    raw_type = page_context.screen_type.casefold() if page_context else "general"
    screen_type = raw_type if raw_type in _SCREEN_TITLES else "general"
    title_index = 1 if locale == "de" else 0
    context: dict[str, object] = {
        "screen_type": screen_type,
        "screen_title": _SCREEN_TITLES[screen_type][title_index],
    }
    if page_context and screen_type in {"research_page", "research_pdf", "benchmarks"}:
        try:
            context["screen_param"] = str(UUID(str(page_context.screen_param)))
        except (TypeError, ValueError, AttributeError):
            pass
    return context


def _is_current_screen_question(text: str) -> bool:
    return any(
        phrase in text
        for phrase in (
            "which page am i on",
            "what page am i on",
            "where am i",
            "current page",
            "which screen",
            "welche seite",
            "auf welcher seite",
            "welcher bildschirm",
            "wo bin ich gerade",
        )
    )


def _is_dashboard_customization_request(text: str) -> bool:
    return any(
        phrase in text
        for phrase in (
            "customize dashboard",
            "customise dashboard",
            "dashboard customization",
            "dashboard anpassen",
            "dashboard bearbeiten",
            "dashboard widgets",
        )
    )


def _contextual_response(content: str, locale: str, screen_context: dict[str, object]) -> str | None:
    text = content.casefold()
    if _is_current_screen_question(text):
        title = str(screen_context["screen_title"])
        project_name = screen_context.get("project_name")
        if locale == "de":
            suffix = f" im Projekt {project_name}" if project_name else ""
            return f"Sie befinden sich derzeit auf der Seite **{title}**{suffix}."
        suffix = f" for project {project_name}" if project_name else ""
        return f"You are currently on **{title}**{suffix}."
    if _is_dashboard_customization_request(text):
        if locale == "de":
            return (
                "Sie können den Dashboard-Bearbeitungsmodus öffnen und dort Widgets hinzufügen, "
                "entfernen, verschieben, neu anordnen, in der Größe ändern oder das Standardlayout "
                "wiederherstellen. Ihre Änderungen werden nur lokal in diesem Browser gespeichert."
            )
        return (
            "You can open dashboard edit mode to add, remove, move, reorder, resize, or reset widgets. "
            "Any layout changes are saved only in this browser."
        )
    return None


def _screen_data_response(content: str, locale: str, screen_context: dict[str, object]) -> str | None:
    """Answer direct screen-data questions from bounded DB data, not handbook text."""
    data = screen_context.get("data")
    if not isinstance(data, dict):
        return None
    kind = data.get("kind")
    text = content.casefold()
    if kind in {"workspace_project_leaderboard", "benchmark_leaderboard"} and _is_direct_score_question(text):
        leaderboard = data.get("leaderboard")
        if not isinstance(leaderboard, list) or not leaderboard:
            return None
        leader = leaderboard[0]
        if not isinstance(leader, dict) or leader.get("score") is None:
            return None
        name = leader.get("project_name")
        score = leader.get("score")
        if locale == "de":
            prefix = "Im aktuell geöffneten Benchmark" if kind == "benchmark_leaderboard" else "Auf dem aktuellen Dashboard"
            return f"{prefix} hat **{name}** aktuell den höchsten GEO-Score: **{score}**."
        prefix = "In the open benchmark" if kind == "benchmark_leaderboard" else "On the current dashboard"
        return f"{prefix}, **{name}** currently has the highest GEO score: **{score}**."
    if kind == "selected_page_score" and _is_direct_score_question(text):
        page = data.get("page")
        if not isinstance(page, dict) or page.get("score") is None:
            return None
        if locale == "de":
            return f"Die aktuell geöffnete Seite hat einen GEO-Score von **{page['score']}**."
        return f"The page currently open has a GEO score of **{page['score']}**."
    if kind == "project_score_summary" and _is_direct_score_question(text):
        top_pages = data.get("top_pages")
        if not isinstance(top_pages, list) or not top_pages:
            return None
        leader = top_pages[0]
        if not isinstance(leader, dict):
            return None
        if locale == "de":
            return f"Im aktuellen Projekt hat **{leader['url']}** den höchsten verfügbaren Seiten-Score: **{leader['score']}**."
        return f"In the current project, **{leader['url']}** has the highest available page score: **{leader['score']}**."
    if kind == "reports_summary" and _is_direct_report_question(text):
        report = data.get("latest_report")
        if isinstance(report, dict):
            status = report.get("status")
            if locale == "de":
                ready = "ist zum Download bereit" if report.get("pdf_ready") else f"hat den Status **{status}**"
                return f"Der letzte formelle Bericht {ready}."
            ready = "is ready to download" if report.get("pdf_ready") else f"has status **{status}**"
            return f"The latest formal report {ready}."
        eligible = data.get("eligible_source_run")
        if isinstance(eligible, dict):
            if locale == "de":
                return "Es gibt noch keinen formellen Bericht, aber die letzte erfolgreiche Analyse ist als Berichtquelle verfügbar."
            return "There is no formal report yet, but the latest successful analysis is available as a report source."
    if kind == "history_summary" and _is_direct_history_question(text):
        failed = data.get("latest_failed_run")
        latest = data.get("latest_run")
        if _asks_why_failed(text) and isinstance(failed, dict):
            code = failed.get("failure_code")
            if locale == "de":
                return f"Der letzte fehlgeschlagene Lauf hat den sicheren Fehlercode **{code}**."
            return f"The latest failed run has the safe failure code **{code}**."
        if isinstance(latest, dict):
            status = latest.get("status")
            stage = latest.get("stage")
            if locale == "de":
                return f"Der letzte Analyselauf hat den Status **{status}**{f' in {stage}' if stage else ''}."
            return f"The latest analysis run has status **{status}**{f' at {stage}' if stage else ''}."
    if kind == "recommendations_summary" and _is_direct_recommendation_question(text):
        tasks = data.get("tasks")
        if isinstance(tasks, list) and tasks:
            task = tasks[0]
            if isinstance(task, dict):
                if locale == "de":
                    return f"Die dringendste offene Empfehlung ist **{task.get('priority')}**: {task.get('description')}"
                return f"The most urgent open recommendation is **{task.get('priority')}**: {task.get('description')}"
        if locale == "de":
            return "Es gibt derzeit keine offenen, aktuellen Empfehlungen."
        return "There are currently no open, current recommendations."
    if kind == "geo_score_summary" and _is_direct_geo_question(text):
        criteria = data.get("weakest_criteria")
        if isinstance(criteria, list) and criteria and isinstance(criteria[0], dict):
            weakest = criteria[0]
            if locale == "de":
                return f"Das schwächste verfügbare Kriterium ist **{weakest.get('name')}** mit **{weakest.get('score')}**."
            return f"The weakest available criterion is **{weakest.get('name')}** at **{weakest.get('score')}**."
    if kind == "selected_pdf_summary" and _is_direct_pdf_question(text):
        pdf = data.get("pdf")
        if isinstance(pdf, dict):
            status = pdf.get("evaluation_status") or pdf.get("document_status")
            score = pdf.get("score")
            if locale == "de":
                suffix = f"; GEO-Score **{score}**" if score is not None else ""
                return f"Das aktuell geöffnete PDF hat den Status **{status}**{suffix}."
            suffix = f"; GEO score **{score}**" if score is not None else ""
            return f"The PDF currently open has status **{status}**{suffix}."
    return None


def _is_direct_score_question(text: str) -> bool:
    return any(
        phrase in text
        for phrase in (
            "highest score", "lowest score", "best score", "top score", "who is first",
            "highest ranked", "höchsten score", "niedrigsten score", "besten score",
            "höchste punktzahl", "niedrigste punktzahl", "an erster stelle",
        )
    )


def _is_direct_report_question(text: str) -> bool:
    return any(phrase in text for phrase in ("latest report", "last report", "report ready", "report status", "letzter bericht", "bericht bereit", "berichtsstatus"))


def _is_direct_history_question(text: str) -> bool:
    return any(phrase in text for phrase in ("latest analysis", "last analysis", "run status", "why did", "letzte analyse", "letzter lauf", "laufstatus", "warum ist"))


def _asks_why_failed(text: str) -> bool:
    return any(phrase in text for phrase in ("why did", "why failed", "warum ist", "warum fehl"))


def _is_direct_recommendation_question(text: str) -> bool:
    return any(phrase in text for phrase in ("most urgent", "top recommendation", "highest impact", "dringendste", "wichtigste empfehlung", "höchste priorität"))


def _is_direct_geo_question(text: str) -> bool:
    return any(phrase in text for phrase in ("weakest criterion", "weakest criteria", "lowest criterion", "schwächstes kriterium", "schwächste kriterien", "niedrigstes kriterium"))


def _is_direct_pdf_question(text: str) -> bool:
    return any(phrase in text for phrase in ("pdf status", "pdf score", "pdf findings", "pdf status", "pdf-score", "pdf befunde"))


def _offer_action_if_requested(session: Any, conversation: CopilotConversation, admin_user_id: UUID, content: str) -> CopilotPendingAction | None:
    if conversation.project_id is None:
        return None
    action_type, payload, description = _infer_action(session, conversation.project_id, content, conversation.locale)
    if action_type is None:
        return None
    try:
        action_definition(action_type)
    except ValueError:
        return None
    project = ProjectRepository.find_by_id(session, conversation.project_id)
    if project is None:
        return None
    payload["preview"] = _action_preview(
        action_type,
        payload=payload,
        project_name=project.name,
        locale=conversation.locale,
        project_id=conversation.project_id,
    )
    now = _now()
    return CopilotPendingAction(
        conversation_id=conversation.id, admin_user_id=admin_user_id, project_id=conversation.project_id,
        action_type=action_type, payload={**payload, "description": description},
        idempotency_key=f"copilot:{secrets.token_urlsafe(18)}", confirmation_token=secrets.token_urlsafe(32),
        expires_at=now + timedelta(seconds=CopilotSettings.from_env().action_ttl_seconds),
        status=CopilotActionStatus.OFFERED, result_summary={}, created_by=admin_user_id, updated_by=admin_user_id,
    )


def _infer_action(session: Any, project_id: UUID, content: str, locale: str) -> tuple[str | None, dict[str, object], str]:
    text = content.casefold()
    latest_run = session.scalar(select(PipelineRun).where(PipelineRun.project_id == project_id).order_by(PipelineRun.created_at.desc()).limit(1))
    if any(word in text for word in ("start analysis", "run analysis", "start an analysis", "analyse starten", "analyse ausführen")):
        return "start_project_analysis", {}, "Start a new full project analysis using the current project settings."
    if latest_run and any(word in text for word in ("retry", "run again", "erneut starten", "wiederholen")):
        return "retry_pipeline_run", {"run_id": str(latest_run.id)}, "Retry the latest project analysis run."
    if latest_run and any(word in text for word in ("cancel analysis", "stop analysis", "analyse abbrechen", "analyse stoppen")):
        return "cancel_pipeline_run", {"run_id": str(latest_run.id)}, "Cancel the active project analysis run."
    if any(word in text for word in ("formal report", "generate report", "report generate", "formellen bericht", "bericht erstellen")):
        completed = _resolve_completed_run(session, project_id, content)
        if completed:
            language = "de" if any(word in text for word in ("german", "deutsch", "almanca")) else "en"
            return "create_formal_report", {"run_id": str(completed.id), "language": language}, f"Generate a {language.upper()} formal report from the selected completed analysis."
    if any(word in text for word in ("archive project", "projekt archivieren")):
        return "set_project_status", {"status": ProjectStatus.ARCHIVED.value}, "Archive this project."
    if any(word in text for word in ("activate project", "projekt aktivieren")):
        return "set_project_status", {"status": ProjectStatus.ACTIVE.value}, "Mark this project as active."
    if any(word in text for word in ("deactivate project", "projekt deaktivieren")):
        return "set_project_status", {"status": ProjectStatus.INACTIVE.value}, "Mark this project as inactive."
    entity_id = _first_uuid(content)
    if entity_id and any(word in text for word in ("analyze page", "analyse page", "seite analysieren")):
        return "trigger_page_analysis", {"page_id": str(entity_id)}, "Run a targeted analysis for this page."
    if entity_id and any(word in text for word in ("mark done", "complete recommendation", "als erledigt markieren")):
        return "update_recommendation", {"recommendation_id": str(entity_id), "status": "done"}, "Mark this recommendation as completed."
    if entity_id and any(word in text for word in ("dismiss recommendation", "dismiss task", "empfehlung verwerfen")):
        return "update_recommendation", {"recommendation_id": str(entity_id), "status": "dismissed"}, "Dismiss this recommendation."
    url = _first_http_url(content)
    if url and any(word in text for word in ("add url", "add this url", "url hinzufügen")):
        normalized = _validate_project_url(session, project_id, url)
        if normalized:
            return "add_project_url", {"url": normalized}, f"Add {normalized} to this project's crawl scope without starting an analysis."
    if any(word in text for word in ("exclude url", "remove url", "url ausschließen", "url entfernen")):
        url_obj = _resolve_project_url(session, project_id, content)
        if url_obj:
            return "exclude_project_url", {"url_id": str(url_obj.id), "url": url_obj.url}, f"Exclude {url_obj.url} from future crawling while keeping its historical findings."
    if any(word in text for word in ("restore url", "url wiederherstellen")):
        rule = _resolve_exclusion_rule(session, project_id, content)
        if rule:
            return "restore_project_url", {"rule_id": str(rule.id), "url": rule.url}, f"Restore {rule.url} to the future crawl scope."
    benchmark = _resolve_named_benchmark(session, content)
    if benchmark and "benchmark" in text and any(word in text for word in ("add", "hinzufügen")):
        return "add_benchmark_member", {"benchmark_id": str(benchmark.id), "benchmark_name": benchmark.name}, f"Add this project to benchmark '{benchmark.name}' as a competitor."
    if benchmark and "benchmark" in text and any(word in text for word in ("remove", "entfernen")):
        return "remove_benchmark_member", {"benchmark_id": str(benchmark.id), "benchmark_name": benchmark.name}, f"Remove this project from benchmark '{benchmark.name}'. Project data will remain available."
    return None, {}, ""


def _resolve_completed_run(session: Any, project_id: UUID, content: str) -> PipelineRun | None:
    requested_id = _first_uuid(content)
    if requested_id:
        candidate = session.get(PipelineRun, requested_id)
        if candidate and candidate.project_id == project_id and candidate.status == PipelineRunStatus.SUCCEEDED:
            return candidate
    ordering = PipelineRun.created_at.asc() if any(word in content.casefold() for word in ("first", "erste")) else PipelineRun.completed_at.desc()
    return session.scalar(
        select(PipelineRun)
        .where(PipelineRun.project_id == project_id, PipelineRun.status == PipelineRunStatus.SUCCEEDED)
        .order_by(ordering)
        .limit(1)
    )


def _first_http_url(content: str) -> str | None:
    match = re.search(r"https?://[^\s<>\"']+", content, flags=re.IGNORECASE)
    return match.group(0).rstrip(".,;:!?)]}") if match else None


def _validate_project_url(session: Any, project_id: UUID, raw_url: str) -> str | None:
    project = ProjectRepository.find_by_id(session, project_id)
    if project is None:
        return None
    normalized = _normalize_url_for_storage(raw_url)
    hostname = re.sub(r"^www\.", "", (re.split(r"/", normalized.split("://", 1)[-1])[0].split(":", 1)[0]).casefold())
    allowed = {host.casefold().removeprefix("www.") for host in project.allowed_hosts}
    return normalized if normalized and hostname in allowed else None


def _resolve_project_url(session: Any, project_id: UUID, content: str) -> URL | None:
    requested_id = _first_uuid(content)
    if requested_id:
        candidate = session.get(URL, requested_id)
        if candidate and candidate.project_id == project_id:
            return candidate
    raw_url = _first_http_url(content)
    if not raw_url:
        return None
    normalized = _normalize_url_for_storage(raw_url)
    return session.scalar(select(URL).where(URL.project_id == project_id, URL.url == normalized).limit(1))


def _resolve_exclusion_rule(session: Any, project_id: UUID, content: str) -> ProjectUrlScopeRule | None:
    requested_id = _first_uuid(content)
    if requested_id:
        candidate = session.get(ProjectUrlScopeRule, requested_id)
        if candidate and candidate.project_id == project_id and candidate.rule_type == ProjectUrlScopeRuleType.EXCLUDE:
            return candidate
    raw_url = _first_http_url(content)
    if not raw_url:
        return None
    normalized = _normalize_url_for_storage(raw_url)
    return session.scalar(
        select(ProjectUrlScopeRule)
        .where(
            ProjectUrlScopeRule.project_id == project_id,
            ProjectUrlScopeRule.rule_type == ProjectUrlScopeRuleType.EXCLUDE,
            ProjectUrlScopeRule.url == normalized,
        )
        .limit(1)
    )


def _resolve_named_benchmark(session: Any, content: str) -> BenchmarkCluster | None:
    match = re.search(
        r"benchmark(?:[\s-]+cluster)?\s+[\"“']?([^\"”?!]+)", content, flags=re.IGNORECASE
    )
    if not match:
        return None
    name = match.group(1).strip(" .,:;\"'”")
    if not name or len(name) > 255:
        return None
    rows = session.scalars(
        select(BenchmarkCluster).where(func.lower(BenchmarkCluster.name) == name.casefold()).limit(2)
    ).all()
    return rows[0] if len(rows) == 1 else None


def _action_preview(
    action_type: str,
    *,
    payload: dict[str, object],
    project_name: str,
    locale: str,
    project_id: UUID,
) -> dict[str, object]:
    target = project_name
    changes = [str(payload.get("description", "Apply the requested change."))]
    follow_up_href: str | None = f"/{locale}/projects/{project_id}/overview"
    if action_type in {"add_project_url", "exclude_project_url", "restore_project_url"}:
        target = str(payload.get("url", project_name))
        follow_up_href = f"/{locale}/projects/{project_id}/research"
    elif action_type in {"add_benchmark_member", "remove_benchmark_member"}:
        target = str(payload.get("benchmark_name", project_name))
        benchmark_id = payload.get("benchmark_id")
        follow_up_href = f"/{locale}/benchmarks/{benchmark_id}" if benchmark_id else None
    elif action_type == "create_formal_report":
        target = f"{project_name} — {str(payload.get('language', 'en')).upper()} report"
        follow_up_href = f"/{locale}/projects/{project_id}/reports"
    elif action_type in {"start_project_analysis", "retry_pipeline_run", "cancel_pipeline_run", "trigger_page_analysis"}:
        follow_up_href = f"/{locale}/projects/{project_id}/history"
    return build_action_preview(action_type, target=target, changes=changes, follow_up_href=follow_up_href)


def _execute_action(action: CopilotPendingAction) -> dict[str, object]:
    project_id = action.project_id
    if action.action_type == "start_project_analysis" and project_id:
        result = trigger_pipeline_run("project-analysis", PipelineRunCreateRequestDto(project_id=project_id), idempotency_key=action.idempotency_key)
        return {"pipeline_run_id": result.id, "status": result.status.value, "disposition": result.disposition}
    if action.action_type == "retry_pipeline_run":
        run_id = UUID(str(action.payload["run_id"]))
        _assert_run_belongs_to_project(run_id, project_id)
        result = retry_pipeline_run(run_id).response
        return {"pipeline_run_id": result.id, "status": result.status.value, "disposition": result.disposition}
    if action.action_type == "cancel_pipeline_run":
        run_id = UUID(str(action.payload["run_id"]))
        _assert_run_belongs_to_project(run_id, project_id)
        result = cancel_pipeline_run(run_id).response
        return {"pipeline_run_id": result.id, "status": result.status.value, "disposition": result.disposition}
    if action.action_type == "create_formal_report" and project_id:
        run_id = UUID(str(action.payload["run_id"]))
        _assert_completed_run_belongs_to_project(run_id, project_id)
        report = create_formal_report(project_id=project_id, source_pipeline_run_id=run_id, language=FormalReportLanguage(str(action.payload["language"])))
        return {"formal_report_id": str(report.id), "status": report.status.value}
    if action.action_type == "trigger_page_analysis" and project_id:
        page_result = trigger_page_analysis(
            project_id,
            UUID(str(action.payload["page_id"])),
            idempotency_key=action.idempotency_key,
        )
        return {
            "pipeline_run_id": str(page_result.pipeline_run_id),
            "status": page_result.status.value,
            "disposition": page_result.disposition,
        }
    if action.action_type == "update_recommendation" and project_id:
        updated = update_recommendation_task(
            project_id,
            UUID(str(action.payload["recommendation_id"])),
            RecommendationTaskUpdateDto(status=RecommendationStatus(str(action.payload["status"]))),
        )
        return {"recommendation_id": str(updated.id), "status": updated.status.value}
    if action.action_type == "set_project_status" and project_id:
        project = update_project(project_id, ProjectUpdateDto(status=ProjectStatus(str(action.payload["status"]))))
        if project is None:
            raise CopilotNotFoundError("Project not found")
        return {"project_id": project.id, "status": project.status.value}
    if action.action_type == "add_project_url" and project_id:
        url_result = add_project_url_scope_url(
            project_id,
            ProjectUrlScopeAddDto(url=str(action.payload["url"]), mode="queue"),
        )
        return {"url": str(action.payload["url"]), "pipeline_run_id": url_result.pipeline_run_id}
    if action.action_type == "exclude_project_url" and project_id:
        exclusion_result = exclude_project_url(project_id, UUID(str(action.payload["url_id"])))
        return {"url": str(action.payload["url"]), "rule_count": len(exclusion_result.scope.rules)}
    if action.action_type == "restore_project_url" and project_id:
        restore_result = restore_project_url_exclusion(project_id, UUID(str(action.payload["rule_id"])))
        return {"url": str(action.payload["url"]), "rule_count": len(restore_result.scope.rules)}
    if action.action_type == "add_benchmark_member" and project_id:
        member = add_benchmark_member(UUID(str(action.payload["benchmark_id"])), project_id)
        return {"benchmark_id": str(action.payload["benchmark_id"]), "project_id": str(member.project_id), "role": member.role}
    if action.action_type == "remove_benchmark_member" and project_id:
        remove_benchmark_member(UUID(str(action.payload["benchmark_id"])), project_id)
        return {"benchmark_id": str(action.payload["benchmark_id"]), "project_id": str(project_id), "removed": True}
    raise CopilotActionError("Unsupported or invalid action")


def _message_dto(message: CopilotMessage, *, pending_action: CopilotPendingAction | None = None, sources: list[CopilotSourceDto] | None = None, actions: list[dict[str, str]] | None = None, suggested_prompts: list[str] | None = None) -> CopilotMessageDto:
    metadata = message.source_metadata or {}
    raw_sources = metadata.get("sources", [])
    if sources is not None:
        source_rows = sources
    elif isinstance(raw_sources, list):
        source_rows = [CopilotSourceDto(**row) for row in raw_sources if isinstance(row, dict)]
    else:
        source_rows = []
    raw_actions = (message.action_metadata or {}).get("actions", [])
    if actions is not None:
        action_rows = actions
    elif isinstance(raw_actions, list):
        action_rows = [row for row in raw_actions if isinstance(row, dict)]
    else:
        action_rows = []
    action_dtos = [CopilotNavigationActionDto(**row) for row in action_rows]
    stored_suggestions = (message.action_metadata or {}).get("suggested_prompts", [])
    resolved_suggestions = suggested_prompts if suggested_prompts is not None else stored_suggestions
    return CopilotMessageDto(
        id=message.id, role=message.role.value, content=message.content, sources=source_rows, actions=action_dtos,
        suggested_prompts=resolved_suggestions if isinstance(resolved_suggestions, list) else [],
        pending_action=_pending_action_dto(pending_action) if pending_action is not None else None,
        model=message.model, input_tokens=message.input_tokens, output_tokens=message.output_tokens, total_tokens=message.total_tokens,
        estimated_cost=message.estimated_cost, cost_currency=message.cost_currency, created_at=message.created_at,
    )


def _pending_action_dto(action: CopilotPendingAction) -> CopilotPendingActionDto:
    raw_preview = action.payload.get("preview")
    return CopilotPendingActionDto(
        id=action.id,
        action_type=action.action_type,
        description=str(action.payload.get("description", "")),
        expires_at=action.expires_at,
        confirmation_token=action.confirmation_token,
        status=action.status.value,
        preview=CopilotActionPreviewDto.parse_obj(raw_preview)
        if isinstance(raw_preview, dict)
        else None,
    )


def _conversation_dto(conversation: CopilotConversation) -> CopilotConversationDto:
    return CopilotConversationDto(id=conversation.id, project_id=conversation.project_id, locale=conversation.locale, summary=conversation.summary, last_message_at=conversation.last_message_at, expires_at=conversation.expires_at, created_at=conversation.created_at)


def _get_owned_conversation(session: Any, admin_user_id: UUID, conversation_id: UUID) -> CopilotConversation:
    conversation = session.scalar(select(CopilotConversation).where(CopilotConversation.id == conversation_id, CopilotConversation.admin_user_id == admin_user_id))
    if conversation is None:
        raise CopilotNotFoundError("Conversation not found")
    return conversation


def _ensure_project(project_id: UUID | None) -> None:
    if project_id is None:
        return
    with get_session() as session:
        if ProjectRepository.find_by_id(session, project_id) is None:
            raise CopilotNotFoundError("Project not found")


def _assert_not_expired(conversation: CopilotConversation) -> None:
    if _as_utc(conversation.expires_at) <= _now():
        raise CopilotActionError("Conversation has expired")


def _assert_action_offer(action: CopilotPendingAction) -> None:
    if action.status != CopilotActionStatus.OFFERED:
        raise CopilotActionError("Action is no longer available")
    if _as_utc(action.expires_at) <= _now():
        action.status = CopilotActionStatus.EXPIRED
        raise CopilotActionError("Action has expired")


def _normalize_locale(locale: str) -> str:
    normalized = locale.casefold().split("-", 1)[0] if locale else "en"
    return normalized if normalized in {"en", "de"} else "en"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _safe_error(exc: Exception) -> str:
    return " ".join(str(exc).split())[:500] or "Copilot action failed"


def _assert_run_belongs_to_project(run_id: UUID, project_id: UUID | None) -> None:
    if project_id is None:
        raise CopilotActionError("Project context is required")
    with get_session() as session:
        run = session.get(PipelineRun, run_id)
        if run is None or run.project_id != project_id:
            raise CopilotActionError("Analysis run was not found for this project")


def _assert_completed_run_belongs_to_project(run_id: UUID, project_id: UUID) -> None:
    with get_session() as session:
        run = session.get(PipelineRun, run_id)
        if run is None or run.project_id != project_id or run.status != PipelineRunStatus.SUCCEEDED:
            raise CopilotActionError("Completed analysis run was not found for this project")


def _first_uuid(value: str) -> UUID | None:
    matched = re.search(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b", value)
    return UUID(matched.group(0)) if matched else None


def _trim_prompt(prompt: str, max_context_tokens: int) -> str:
    """Keep a conservative character approximation below the configured model context limit."""
    max_chars = max(1, max_context_tokens) * 4
    if len(prompt) <= max_chars:
        return prompt
    return f"{prompt[:max_chars]}\n\n[Context truncated for safety.]"
