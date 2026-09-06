from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CopilotActionDefinition:
    action_type: str
    title: str
    impact: str
    reversible: bool
    may_start_processing: bool = False


ACTION_REGISTRY: dict[str, CopilotActionDefinition] = {
    "start_project_analysis": CopilotActionDefinition("start_project_analysis", "Start project analysis", "Starts a new analysis and may consume AI processing.", False, True),
    "retry_pipeline_run": CopilotActionDefinition("retry_pipeline_run", "Retry analysis", "Retries the selected analysis and may consume AI processing.", False, True),
    "cancel_pipeline_run": CopilotActionDefinition("cancel_pipeline_run", "Cancel analysis", "Stops the active analysis run.", False),
    "create_formal_report": CopilotActionDefinition("create_formal_report", "Generate formal report", "Generates a report from the selected completed analysis and may consume AI processing.", False, True),
    "trigger_page_analysis": CopilotActionDefinition("trigger_page_analysis", "Analyse page", "Runs a targeted page analysis and may consume AI processing.", False, True),
    "update_recommendation": CopilotActionDefinition("update_recommendation", "Update recommendation", "Updates the task status for this recommendation.", True),
    "set_project_status": CopilotActionDefinition("set_project_status", "Update project status", "Updates this project's lifecycle status.", True),
    "add_project_url": CopilotActionDefinition("add_project_url", "Add URL to project scope", "Adds a URL to future project crawling without starting an analysis.", True),
    "exclude_project_url": CopilotActionDefinition("exclude_project_url", "Exclude URL from project scope", "Excludes the URL from future crawling while keeping its historical findings.", True),
    "restore_project_url": CopilotActionDefinition("restore_project_url", "Restore URL to project scope", "Removes the exclusion rule; historical findings remain unchanged.", True),
    "add_benchmark_member": CopilotActionDefinition("add_benchmark_member", "Add project to benchmark", "Adds this project as a competitor; no project data is copied or deleted.", True),
    "remove_benchmark_member": CopilotActionDefinition("remove_benchmark_member", "Remove project from benchmark", "Removes only benchmark membership; project data and analyses remain available.", True),
}


def action_definition(action_type: str) -> CopilotActionDefinition:
    definition = ACTION_REGISTRY.get(action_type)
    if definition is None:
        raise ValueError("Unsupported Copilot action")
    return definition


def build_action_preview(action_type: str, *, target: str, changes: list[str], follow_up_href: str | None) -> dict[str, Any]:
    definition = action_definition(action_type)
    return {
        "title": definition.title,
        "target": target,
        "changes": changes,
        "impact": definition.impact,
        "reversible": definition.reversible,
        "may_start_processing": definition.may_start_processing,
        "follow_up_href": follow_up_href,
    }
