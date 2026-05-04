from prefect import flow, task

from pipelines.db.repository import URLRepository
from pipelines.crawler.worker import Worker

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import asyncio


@task
async def process_task(worker, obj):
    await worker.process(obj)


@flow
def worker_flow():
    engine = create_engine("postgresql://user:pass@localhost:5433/app")
    Session = sessionmaker(bind=engine)
    db = Session()

    repo = URLRepository(db)
    worker = Worker(repo)

    pending = repo.get_pending(limit=20)

   ## loop = asyncio.get_event_loop()

    tasks = [process_task.submit(worker, obj) for obj in pending]

    for t in tasks:
        t.result()