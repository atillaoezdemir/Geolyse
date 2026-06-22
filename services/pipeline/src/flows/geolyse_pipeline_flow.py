from __future__ import annotations

import asyncio
from typing import Any, Coroutine, cast
from uuid import UUID

from prefect import flow, get_run_logger

from flows.domain_sample_classification_flow import domain_sample_classification_flow
from flows.sitemap_flow import sitemap_flow
from flows.thws_project import (
    THWS_DOMAIN,
    THWS_SEED_URL,
    THWS_SITEMAP_URL,
    get_or_create_thws_project_id,
)
from flows.worker_flow import worker_flow


DEFAULT_DISCOVERY_LIMIT = 200
DEFAULT_WORKER_LIMIT = 20
DEFAULT_CLASSIFICATION_LIMIT = 200


@flow(name="geolyse-pipeline-flow")
async def geolyse_pipeline_flow(
    project_id: UUID | None = None,
    sitemap_url: str | None = THWS_SITEMAP_URL,
    seed_url: str = THWS_SEED_URL,
    domain: str = THWS_DOMAIN,
    discovery_limit: int = DEFAULT_DISCOVERY_LIMIT,
    worker_limit: int = DEFAULT_WORKER_LIMIT,
    classification_limit: int = DEFAULT_CLASSIFICATION_LIMIT,
) -> None:
    logger = get_run_logger()

    resolved_project_id = project_id or get_or_create_thws_project_id()

    logger.info("Starting GEOlyse pipeline for project_id=%s", resolved_project_id)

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

    logger.info("Finished GEOlyse pipeline")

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
