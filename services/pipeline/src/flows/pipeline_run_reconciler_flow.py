from __future__ import annotations

from prefect import flow, get_run_logger

from packages.core.pipeline_orchestration.reconciler import reconcile_pipeline_runs


@flow(name="pipeline-run-reconciler-flow")
def pipeline_run_reconciler_flow() -> dict[str, int]:
    result = reconcile_pipeline_runs()
    get_run_logger().info("pipeline_run_reconciliation_completed", extra=result)
    return result
