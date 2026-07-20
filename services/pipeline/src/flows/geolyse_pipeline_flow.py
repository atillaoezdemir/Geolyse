from __future__ import annotations

import asyncio
from typing import Any, Coroutine, cast
from uuid import UUID

from prefect import flow, get_run_logger
from sqlalchemy.orm import Session

from flows.domain_sample_classification_flow import domain_sample_classification_flow
from flows.sitemap_flow import sitemap_flow
from flows.thws_project import (
    THWS_DOMAIN,
    THWS_SEED_URL,
    THWS_SITEMAP_URL,
    get_or_create_thws_project_id,
)
from flows.worker_flow import worker_flow
from infra.db.session import get_session
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.pipeline_runs import (
    PipelineRunStatus,
    sanitized_pipeline_exception_message,
    sanitized_pipeline_exception_type,
)


DEFAULT_DISCOVERY_LIMIT = 200
DEFAULT_WORKER_LIMIT = 20
DEFAULT_CLASSIFICATION_LIMIT = 200


@flow(name="geolyse-pipeline-flow")
async def geolyse_pipeline_flow(
    pipeline_run_id: UUID | str | None = None,
    project_id: UUID | None = None,
    sitemap_url: str | None = THWS_SITEMAP_URL,
    seed_url: str = THWS_SEED_URL,
    domain: str = THWS_DOMAIN,
    discovery_limit: int = DEFAULT_DISCOVERY_LIMIT,
    worker_limit: int = DEFAULT_WORKER_LIMIT,
    classification_limit: int = DEFAULT_CLASSIFICATION_LIMIT,
) -> None:
    logger = get_run_logger()
    pipeline_run_tracker = PipelineRunTracker(
        pipeline_run_id=pipeline_run_id,
        pipeline_name="geolyse-pipeline-flow",
        prefect_flow_run_id=_current_prefect_flow_run_id(),
    )

    try:
        pipeline_run_tracker.mark_running()

        resolved_project_id = project_id or get_or_create_thws_project_id()

        logger.info(
            "geolyse_pipeline_started",
            extra={
                "pipeline_run_id": str(pipeline_run_tracker.pipeline_run_id)
                if pipeline_run_tracker.pipeline_run_id is not None
                else None,
                "prefect_flow_run_id": pipeline_run_tracker.prefect_flow_run_id,
                "pipeline_name": pipeline_run_tracker.pipeline_name,
                "project_id": str(resolved_project_id),
                "status": PipelineRunStatus.RUNNING.value,
            },
        )

        sitemap_flow(
            project_id=resolved_project_id,
            sitemap_url=sitemap_url,
            seed_url=seed_url,
            max_discovered_urls=discovery_limit,
        )

        await worker_flow(
            project_id=resolved_project_id,
            limit=worker_limit,
        )

        domain_sample_classification_flow(
            domain=domain,
            limit=classification_limit,
        )

        pipeline_run_tracker.mark_succeeded()
        logger.info(
            "geolyse_pipeline_completed",
            extra={
                "pipeline_run_id": str(pipeline_run_tracker.pipeline_run_id)
                if pipeline_run_tracker.pipeline_run_id is not None
                else None,
                "prefect_flow_run_id": pipeline_run_tracker.prefect_flow_run_id,
                "pipeline_name": pipeline_run_tracker.pipeline_name,
                "project_id": str(resolved_project_id),
                "status": PipelineRunStatus.SUCCEEDED.value,
            },
        )
    except Exception as exc:
        logger.exception(
            "geolyse_pipeline_failed",
            extra={
                "pipeline_run_id": str(pipeline_run_tracker.pipeline_run_id)
                if pipeline_run_tracker.pipeline_run_id is not None
                else None,
                "prefect_flow_run_id": pipeline_run_tracker.prefect_flow_run_id,
                "pipeline_name": pipeline_run_tracker.pipeline_name,
                "error_type": sanitized_pipeline_exception_type(exc),
            },
        )
        pipeline_run_tracker.mark_failed(exc)
        raise


class PipelineRunTracker:
    def __init__(
        self,
        pipeline_run_id: UUID | str | None,
        pipeline_name: str,
        prefect_flow_run_id: str | None,
    ) -> None:
        self.pipeline_run_id = _parse_pipeline_run_id(pipeline_run_id)
        self.pipeline_name = pipeline_name
        self.prefect_flow_run_id = prefect_flow_run_id

    def mark_running(self) -> None:
        self._transition(PipelineRunStatus.RUNNING)

    def mark_succeeded(self) -> None:
        self._transition(PipelineRunStatus.SUCCEEDED)

    def mark_failed(self, exc: BaseException) -> None:
        if self.pipeline_run_id is None:
            return

        with get_session() as session:
            pipeline_run = self._find_pipeline_run(session=session)
            PipelineRunRepository.record_failure(
                session=session,
                pipeline_run=pipeline_run,
                error_type=sanitized_pipeline_exception_type(exc),
                error_message=sanitized_pipeline_exception_message(exc),
            )

    def _transition(
        self,
        status: PipelineRunStatus,
    ) -> None:
        if self.pipeline_run_id is None:
            return

        with get_session() as session:
            pipeline_run = self._find_pipeline_run(session=session)
            previous_status = pipeline_run.status

            if self.prefect_flow_run_id is not None and pipeline_run.prefect_flow_run_id is None:
                PipelineRunRepository.attach_prefect_flow_run_id(
                    session=session,
                    pipeline_run=pipeline_run,
                    prefect_flow_run_id=self.prefect_flow_run_id,
                )

            PipelineRunRepository.transition_status(
                session=session,
                pipeline_run=pipeline_run,
                new_status=status,
            )

            get_run_logger().info(
                "pipeline_run_status_transitioned",
                extra={
                    "pipeline_run_id": str(pipeline_run.id),
                    "prefect_flow_run_id": pipeline_run.prefect_flow_run_id,
                    "pipeline_name": pipeline_run.pipeline_name,
                    "previous_status": previous_status.value,
                    "new_status": status.value,
                },
            )

    def _find_pipeline_run(
        self,
        session: Session,
    ) -> PipelineRun:
        if self.pipeline_run_id is None:
            raise RuntimeError("pipeline_run_id is required")

        pipeline_run = PipelineRunRepository.find_by_id(
            session=session,
            entity_id=self.pipeline_run_id,
        )

        if pipeline_run is None:
            raise ValueError(f"Pipeline run not found: {self.pipeline_run_id}")

        return pipeline_run


def _parse_pipeline_run_id(value: UUID | str | None) -> UUID | None:
    if value is None:
        return None

    if isinstance(value, UUID):
        return value

    return UUID(value)


def _current_prefect_flow_run_id() -> str | None:
    try:
        from prefect.runtime import flow_run as runtime_flow_run
    except Exception:
        return None

    flow_run_id = getattr(runtime_flow_run, "id", None)
    if flow_run_id is None:
        return None

    return str(flow_run_id)


if __name__ == "__main__":
    asyncio.run(
        cast(
            Coroutine[Any, Any, None],
            geolyse_pipeline_flow(
                discovery_limit=20,
                worker_limit=20,
                classification_limit=20,
            ),
        )
    )
