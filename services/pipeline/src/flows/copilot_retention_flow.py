from __future__ import annotations

from prefect import flow, get_run_logger

from packages.core.copilot_retention import purge_expired_copilot_conversations


@flow(name="copilot-retention-flow")
def copilot_retention_flow() -> dict[str, int]:
    deleted = purge_expired_copilot_conversations()
    result = {"deleted_conversations": deleted}
    get_run_logger().info("copilot_retention_completed", extra=result)
    return result
