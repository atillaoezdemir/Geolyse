# GEOlyse Agent Guide

This is the canonical instruction file for coding agents working in this repository.
Use it together with the focused docs in `docs/`.

## Project Shape

GEOlyse is a Python 3.12 backend and pipeline project with a separate Next.js blog
frontend.

- API: FastAPI in `services/api/src/`
- Pipelines: Prefect 2 flows and tasks in `services/pipeline/src/`
- Shared domain/data code: SQLAlchemy models, repositories, and logging in `packages/core/`
- Database wiring: `infra/db/session.py`
- Migrations: Alembic in `migrations/`
- Tests: pytest in `tests/`
- Frontend: `frontend/geoAnalysis/`

When editing the frontend, follow `frontend/geoAnalysis/AGENTS.md`
first. The root Python/backend guidance still applies for cross-cutting changes.

## Local Commands

Prefer Poetry for local Python work:

```bash
poetry install
poetry run pytest
poetry run ruff check .
poetry run mypy .
```

Useful focused commands:

```bash
poetry run pytest tests/api/test_project_router.py
poetry run ruff check services packages infra tests
poetry run mypy services packages infra tests
```

Container workflow:

```bash
docker compose up --build
docker compose exec api alembic upgrade head
docker compose exec api alembic revision --autogenerate -m "describe_change"
```

Frontend workflow:

```bash
cd frontend/geoAnalysis
npm install
npm run dev
npm run lint
```

## Python Standards

- Python version is 3.12.
- Formatting/linting is Ruff with line length 100.
- Type checking is MyPy with namespace packages enabled.
- Pydantic is pinned to v1 (`pydantic <2`), so do not use Pydantic v2 APIs.
- Prefect is v2, so verify API usage against Prefect 2 conventions.
- SQLAlchemy is v2 style. Prefer `select(...)`, `Mapped[...]`, and `mapped_column(...)`.
- Keep imports absolute and consistent with the existing package layout.

## Architecture Boundaries

- Keep FastAPI routers thin. Routers should validate/request-route, call service functions,
  and translate missing entities into HTTP errors.
- Put API use-case orchestration in `services/api/src/*/services.py`.
- Put reusable persistence queries in repositories under `packages/core/db/repositories/`.
- Put DB models under `packages/core/db/models/`; add Alembic migrations for schema changes.
- Keep pipeline orchestration in `services/pipeline/src/flows/`.
- Keep HTTP crawling/extraction clients under `services/pipeline/src/crawler/`.
- Avoid importing API modules from pipeline modules unless there is a deliberate shared contract.
  Shared logic belongs in `packages/core/` or a small dedicated shared module.

## Pipeline Rules

- Flows should compose tasks and services; tasks should do one observable unit of work.
- Prefer idempotent pipeline writes. Use repository upserts or project-scoped unique keys when
  loading URLs and external snapshots.
- Keep transaction boundaries explicit. `get_session()` commits on normal exit; repositories
  should not surprise-call commits unless their existing API exposes a `commit` flag.
- For writes, mutate objects and add new rows to the active session; `get_session()` owns
  commit/rollback. Use explicit `flush()` only when there is no cleaner way to get DB-generated
  state before leaving the session.
- Network-facing tasks should have clear limits and retries where appropriate.
- Do not hide broad exceptions unless the fallback is intentional and logged or documented.
- LLM step prompts live in the database so admins can edit them, and `ensure_default_llm_config`
  refreshes a stored prompt only when it still matches a prompt this repository shipped. When you
  change a prompt in `packages/core/llm_pipeline/defaults.py`, append the exact previous text to
  `SUPERSEDED_PROMPTS` in the same file, or running environments will keep the old prompt.

## Pipeline Execution Tracking

- Treat `packages/core/pipeline_runs.py` as the single source of truth for pipeline-run statuses,
  allowed transitions, terminal states, and sanitized failure summaries.
- Do not duplicate pipeline-run transition validation in routers, API services, repositories, or
  Prefect flows. Use the shared state-machine helpers and `PipelineRunRepository`.
- New API-triggered pipelines must create a persistent `pipeline_runs` row before triggering
  Prefect, pass `pipeline_run_id` into the flow, and store the returned Prefect flow-run ID.
- Terminal pipeline-run states must remain terminal. Add a new state only when the existing
  lifecycle cannot represent a real production condition.

See `docs/PYTHON_PIPELINE_PRACTICES.md` for more detail.

## Database And Migrations

- Import new models in `packages/core/db/models/__init__.py` so Alembic sees metadata.
- Models and migrations must agree. Run `alembic check` against a database built from the
  migration history before opening a merge request; see the README for the one-off command.
- Never create or alter tables and columns outside Alembic, not even on a shared database. This
  has already produced untracked tables and columns that no migration can reproduce.
- Generate migrations with Alembic and review the diff before committing.
- Migration files should be deterministic, minimal, and reversible when practical.
- Do not edit old applied migrations unless explicitly asked; add a new migration.
- There is no local database. `DATABASE_URL` points at the hosted PostgreSQL instance, and
  every environment shares it. Prefect keeps its own run bookkeeping in its container.

## Testing Expectations

- Add or update pytest coverage for changed API behavior, repository behavior, URL
  normalization, classification heuristics, and pipeline control flow.
- Mock network clients in unit tests. Do not depend on live web pages or Prefect cloud services
  for normal test runs.
- If a change touches Alembic or DB model fields, test at least the model/repository behavior
  and run the migration path when Docker is available.
- Keep tests deterministic; avoid relying on external dates, live sites, or request order.

## Security And Secrets

- Do not add secrets to tracked files. Use `.env`, local shell environment, or Docker Compose
  variable interpolation.
- Redact tokens, API keys, and customer data in logs, docs, examples, and test fixtures.

## Before Finishing A Change

Run the smallest useful verification first, then broaden if the change is shared:

```bash
poetry run pytest
poetry run ruff check .
poetry run mypy .
```

If dependencies changed:

```bash
poetry lock
docker compose build
```

If frontend changed:

```bash
cd frontend/geoAnalysis
npm run lint
npm run build
```

Document any command you could not run and why.
