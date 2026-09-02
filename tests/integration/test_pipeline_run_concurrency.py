from __future__ import annotations

import os
import threading
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, event, select, text
from sqlalchemy.orm import Session, sessionmaker

import packages.core.db.models  # noqa: F401
from packages.core.db.models.Base import Base
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.Project import Project
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.pipeline_runs import ACTIVE_PIPELINE_RUN_STATUSES


def test_two_postgres_transactions_create_exactly_one_active_run() -> None:
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL concurrency tests")
    assert database_url is not None
    if not database_url.startswith("postgresql"):
        pytest.skip("Pipeline concurrency test requires PostgreSQL")

    admin_engine = create_engine(database_url)
    schema_name = f"pipeline_concurrency_{uuid4().hex}"
    with admin_engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema_name}"'))

    engine = create_engine(database_url)

    @event.listens_for(engine, "connect")
    def _set_search_path(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute(f'SET search_path TO "{schema_name}"')
        cursor.close()

    try:
        Base.metadata.create_all(engine)
        session_factory = sessionmaker(bind=engine, expire_on_commit=False)
        with session_factory() as session:
            project = _project()
            session.add(project)
            session.commit()
            project_id = project.id

        barrier = threading.Barrier(2)
        outcomes: list[tuple[bool, bool]] = []
        errors: list[BaseException] = []

        def create_run(key: str) -> None:
            try:
                with session_factory() as session:
                    barrier.wait(timeout=5)
                    result = PipelineRunRepository.create_pending_submission_atomic(
                        session,
                        "project-analysis",
                        project_id,
                        idempotency_key=key,
                    )
                    session.commit()
                    outcomes.append((result.created, result.replayed))
            except BaseException as exc:  # pragma: no cover - diagnostic for threaded failures
                errors.append(exc)

        threads = [
            threading.Thread(target=create_run, args=("request-a",)),
            threading.Thread(target=create_run, args=("request-b",)),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=15)

        assert not errors
        assert sorted(outcomes) == [(False, False), (True, False)]
        with Session(engine) as session:
            active = list(
                session.scalars(
                    select(PipelineRun).where(
                        PipelineRun.project_id == project_id,
                        PipelineRun.status.in_(ACTIVE_PIPELINE_RUN_STATUSES),
                    )
                ).all()
            )
        assert len(active) == 1
    finally:
        engine.dispose()
        with admin_engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema_name}" CASCADE'))
        admin_engine.dispose()


def _project() -> Project:
    domain = f"{uuid4()}.example.com"
    return Project(
        name="Concurrency Test",
        domain=domain,
        base_url=f"https://{domain}",
        website_url=f"https://{domain}",
        sitemap_url="",
        keywords=[],
        data_sources=[],
        allowed_hosts=[domain],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
