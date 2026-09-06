from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class HelpActionDefinition:
    id: str
    label: str
    route_template: str
    requires_project: bool = False


ACTION_REGISTRY: dict[str, HelpActionDefinition] = {
    "open_dashboard": HelpActionDefinition("open_dashboard", "Open dashboard", "/{locale}/dashboard"),
    "open_projects": HelpActionDefinition("open_projects", "Open projects", "/{locale}/projects"),
    "open_create_project": HelpActionDefinition("open_create_project", "Create project", "/{locale}/projects/new"),
    "open_project_overview": HelpActionDefinition("open_project_overview", "Open project overview", "/{locale}/projects/{project_id}/overview", True),
    "open_project_settings": HelpActionDefinition("open_project_settings", "Open project settings", "/{locale}/projects/{project_id}/settings", True),
    "open_history": HelpActionDefinition("open_history", "Open analysis history", "/{locale}/projects/{project_id}/history", True),
    "open_geo_score": HelpActionDefinition("open_geo_score", "Open GEO score", "/{locale}/projects/{project_id}/geo-score", True),
    "open_recommendations": HelpActionDefinition("open_recommendations", "Open recommendations", "/{locale}/projects/{project_id}/recommendations", True),
    "open_reports": HelpActionDefinition("open_reports", "Open reports", "/{locale}/projects/{project_id}/reports", True),
    "open_tasks": HelpActionDefinition("open_tasks", "Open tasks", "/{locale}/tasks"),
    "open_research": HelpActionDefinition("open_research", "Open research", "/{locale}/projects/{project_id}/research", True),
    "open_benchmarks": HelpActionDefinition("open_benchmarks", "Open benchmarks", "/{locale}/benchmarks"),
    "open_create_benchmark": HelpActionDefinition("open_create_benchmark", "Create benchmark", "/{locale}/benchmarks/new"),
    "open_account": HelpActionDefinition("open_account", "Open account", "/{locale}/account"),
    "open_ai_pipeline_admin": HelpActionDefinition("open_ai_pipeline_admin", "Open AI pipeline admin", "/{locale}/admin/ai-pipeline"),
    "open_site_fetch_admin": HelpActionDefinition("open_site_fetch_admin", "Open site fetch admin", "/{locale}/admin/site-fetch"),
    "start_analysis": HelpActionDefinition("start_analysis", "Start analysis", "/{locale}/projects/{project_id}/history", True),
    "contact_support": HelpActionDefinition("contact_support", "Open dashboard", "/{locale}/dashboard"),
}


def build_action(action_id: str, *, locale: str, project_id: UUID | None = None) -> dict[str, str] | None:
    definition = ACTION_REGISTRY.get(action_id)
    if definition is None or (definition.requires_project and project_id is None):
        return None
    href = definition.route_template.format(locale=locale, project_id=project_id)
    return {"id": definition.id, "label": definition.label, "href": href}


def build_project_page_action(*, locale: str, project_id: UUID, page_id: UUID) -> dict[str, str]:
    """Build a deep link only after the Copilot resolver has scoped the page to its project."""
    return {
        "id": f"open_page:{page_id}",
        "label": "Open page findings",
        "href": f"/{locale}/projects/{project_id}/research/pages/{page_id}",
    }


def build_project_pdf_action(*, locale: str, project_id: UUID, pdf_id: UUID) -> dict[str, str]:
    """Build a deep link only after the Copilot resolver has scoped the PDF to its project."""
    return {
        "id": f"open_pdf:{pdf_id}",
        "label": "Open PDF findings",
        "href": f"/{locale}/projects/{project_id}/research/pdfs/{pdf_id}",
    }
