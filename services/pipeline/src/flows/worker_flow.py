from typing import Any

from prefect import flow, task

from crawler.worker import Worker
from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository


@task
async def process_task(db: Any, obj: Any) -> None:
    worker = Worker(db)
    await worker.process(obj)


@flow(name="worker-flow")
async def worker_flow() -> None:
    with get_session() as session:
        pending = URLRepository.find_pending_urls(session, limit=20)

        for obj in pending:
            await process_task(session, obj)


if __name__ == "__main__":
    worker_flow()