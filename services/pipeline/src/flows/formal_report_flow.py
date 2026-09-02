from __future__ import annotations

from uuid import UUID

from prefect import flow

from flows.geolyse_pipeline_flow import PipelineRunTracker, _current_prefect_flow_run_id
from flows.llm_scoring.client import GeminiClient
from packages.core.formal_reports import generate_formal_report
from packages.core.pipeline_runs import PipelineStageName


@flow(name="formal-report-flow")
async def formal_report_flow(
    pipeline_run_id: UUID | str,
    formal_report_id: UUID | str,
) -> None:
    tracker = PipelineRunTracker(
        pipeline_run_id=pipeline_run_id,
        pipeline_name="formal-report",
        prefect_flow_run_id=_current_prefect_flow_run_id(),
    )
    try:
        tracker.mark_running()
        await tracker.run_stage(
            PipelineStageName.FORMAL_REPORT_GENERATION,
            lambda: generate_formal_report(UUID(str(formal_report_id)), GeminiClient()),
        )
        tracker.mark_succeeded()
    except Exception as exc:
        tracker.mark_failed(exc)
        raise
