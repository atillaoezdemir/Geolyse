from __future__ import annotations

import asyncio
from typing import Any, Coroutine, cast
from uuid import UUID

from prefect import flow, task

from crawler.worker import Worker
from flows.thws_project import get_or_create_thws_project_id
from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository


DEFAULT_WORKER_LIMIT = 20


@task
async def process_task(url_id: UUID) -> bool:
    with get_session() as session:
        url_obj = URLRepository.find_by_id(
            session=session,
            entity_id=url_id,
        )

        if url_obj is None:
            raise ValueError(f"URL not found: {url_id}")

        worker = Worker(session)
        return await worker.process(url_obj)


@flow(name="worker-flow")
async def worker_flow(
    project_id: UUID | None = None,
    limit: int = DEFAULT_WORKER_LIMIT,
) -> dict[str, int]:
    resolved_project_id = project_id or get_or_create_thws_project_id()

    with get_session() as session:
        pending_url_ids = URLRepository.find_pending_url_ids(
            session=session,
            project_id=resolved_project_id,
            limit=limit,
        )

    processed_count = 0
    failed_count = 0
    for url_id in pending_url_ids:
        if await process_task(url_id):
            processed_count += 1
        else:
            failed_count += 1

    return {
        "selected_url_count": len(pending_url_ids),
        "processed_url_count": processed_count,
        "failed_url_count": failed_count,
    }


if __name__ == "__main__":
    asyncio.run(cast(Coroutine[Any, Any, None], worker_flow()))
