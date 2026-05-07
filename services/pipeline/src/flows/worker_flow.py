from typing import Any
from prefect import flow, task

from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository
from services.pipeline.src.crawler.worker import Worker


@task
async def process_task(db: Any, obj: Any) -> None:  # noqa: E402
    worker: Worker = Worker(db)
    await worker.process(obj)


@flow
def worker_flow() -> None:
    with get_session() as session:
        pending = URLRepository.find_pending_urls(session, limit=20)
        tasks = [process_task.submit(session, obj) for obj in pending]

    for t in tasks:
        t.result()