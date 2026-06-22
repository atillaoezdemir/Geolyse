# Python Pipeline Practices

This guide captures the project-specific best practices for GEOlyse Python pipeline work.

## Dependency And Tooling Baseline

The root `pyproject.toml` defines the backend/pipeline environment:

- Python: `^3.12`
- FastAPI and Uvicorn for the API
- SQLAlchemy 2, Alembic, PostgreSQL driver
- Prefect 2 for orchestration
- Pydantic v1 (`<2`)
- Ruff, MyPy, pytest, pytest-mock, pre-commit for development

Do not add a second Python package manager. Use Poetry:

```bash
poetry add package-name
poetry add --group dev package-name
poetry lock
```

Keep dependency changes narrow. If a dependency is only used by tests or tooling, put it in the
dev group.

## Flow Design

Prefer this shape:

```text
flow -> task/service -> repository/client -> model/external system
```

Flows should:

- Accept explicit inputs such as `project_id`, limits, domain, or source URL.
- Keep sensible defaults for local/demo runs, but let callers override them.
- Compose smaller tasks rather than embedding all work in one function.
- Log major milestones and counts.
- Return summaries or IDs when the caller can use them.

Tasks should:

- Do one unit of work.
- Be deterministic for a given input when possible.
- Keep network calls isolated behind client classes or service objects.
- Make retries explicit for flaky external systems.
- Avoid hidden global state.

## Database Writes

Use repositories for persistence and pass sessions from the caller:

```python
with get_session() as session:
    URLRepository.upsert(
        session=session,
        project_id=project_id,
        url=url,
    )
```

Guidelines:

- Let `get_session()` commit on successful context exit and roll back on exceptions.
- Do not add repository-level `commit` flags for normal write paths.
- Avoid explicit `session.flush()`; pre-generate UUIDs when a flow needs to return a new ID.
- Keep repository methods idempotent when they ingest external data.
- Normalize URLs before comparing or storing them.
- Prefer project-scoped unique constraints for crawl data.
- Do not let a flow directly construct SQL queries when a repository method belongs there.

## External Calls

External calls should be easy to mock in tests.

- Keep HTTP code in `services/pipeline/src/crawler/`.
- Give client methods typed inputs and outputs.
- Add timeouts and clear error handling.
- Avoid printing secrets, full tokens, or raw private payloads.
- Use Prefect retries for transient provider failures.

For Google Maps work, use `GoogleMapsClient` or an injected/mockable equivalent. Do not place API
keys in source files, docs, or tests.

## Classification Pipeline

Page classification is organized as:

- `tasks/load_domain_urls_task.py`
- `tasks/fetch_pages_task.py`
- `tasks/parse_pages_task.py`
- `tasks/classify_pages_task.py`
- `classifier/heuristics.py`
- `models/`

When changing classification:

- Keep heuristic changes explainable and represented in `ClassificationReason`.
- Add tests for edge cases and confidence behavior.
- Keep parsed-page models small and typed.
- Avoid coupling classification to one domain unless the flow name/default makes that explicit.

## Alembic Workflow

When changing models:

1. Update SQLAlchemy model(s).
2. Ensure model modules are imported by `packages/core/db/models/__init__.py`.
3. Generate a migration:

   ```bash
   docker compose exec api alembic revision --autogenerate -m "describe_change"
   ```

4. Review the generated migration for accidental drops or type surprises.
5. Apply it:

   ```bash
   docker compose exec api alembic upgrade head
   ```

6. Add or update tests around repository/model behavior.

## Testing Strategy

Use pytest for backend and pipeline tests:

```bash
poetry run pytest
```

Recommended coverage by change type:

- Router change: FastAPI `TestClient` tests.
- Service change: service tests with mocked repositories/session where useful.
- Repository/model change: DB-backed tests or focused integration tests.
- URL normalization: pure unit tests with representative URL variants.
- Flow/task change: mock network clients and assert repository/task interactions.
- Migration change: run Alembic upgrade against Docker PostgreSQL when available.

Avoid normal test dependence on:

- Live web pages
- Google Maps
- Network timing
- Existing local database rows
- Prefect server availability

## Quality Gates

Before handing off Python work, try:

```bash
poetry run ruff check .
poetry run mypy .
poetry run pytest
```

If the full suite is slow or blocked, run the focused tests for the files changed and document the
remaining risk.

## Common Pitfalls

- Do not use Pydantic v2 APIs such as `model_validate` or `model_dump`.
- Do not add SQLAlchemy models without migrations.
- Do not add direct DB sessions inside low-level helpers that should receive a session.
- Do not introduce live-network tests for crawler or Google Maps behavior.
- Do not copy the inline API key pattern from `docker-compose.yml`.
- Do not make pipeline defaults so large that local development becomes expensive or slow.
