# Architecture

This document maps the codebase so agents can make changes in the right layer.

## Runtime Overview

GEOlyse has four main backend concerns:

1. FastAPI exposes project-facing endpoints from `services/api/src/`.
2. Prefect flows discover URLs, crawl pages, classify page samples, and collect Google Maps
   snapshots from `services/pipeline/src/`.
3. SQLAlchemy models and repositories in `packages/core/db/` own persistence.
4. Alembic migrations in `migrations/` keep PostgreSQL schema in sync with models.

Docker Compose starts:

- `api`: runs Alembic upgrade, then Uvicorn on port `8000`
- `db`: PostgreSQL 16, exposed on host port `5433`
- `prefect`: Prefect 2 server/UI on port `4200`
- `worker`: Prefect worker for `default-pool`

## Python Package Layout

```text
services/
  api/src/
    main.py
    project/
      router.py
      schemas.py
      services.py
  pipeline/src/
    crawler/
    flows/
packages/
  core/
    db/models/
    db/repositories/
    logging/
infra/
  db/session.py
migrations/
tests/
```

The Docker API container sets `PYTHONPATH=/app`. Docker Compose additionally includes
`/app/services/pipeline/src` for pipeline imports such as `from flows...` and `from crawler...`.

## API Layer

Entry point: `services/api/src/main.py`

Current project API:

- `services/api/src/project/router.py`: FastAPI route declarations
- `services/api/src/project/services.py`: use-case functions and DB sessions
- `services/api/src/project/schemas.py`: Pydantic v1 response DTOs
- `services/api/src/pipelines/`: API-triggered Prefect pipeline runs, stage progress, metrics and
  status retrieval

Best practice:

- Validate HTTP shape in routers.
- Keep business branching in services.
- Keep SQL and persistence details in repositories.
- Keep DTOs aligned with SQLAlchemy models. When adding/removing model fields, update schemas,
  tests, and migrations together.
- Pipeline trigger endpoints follow `POST /pipelines/{pipeline_name}/runs`; status lookups follow
  `GET /pipeline-runs/{run_id}`.

## Data Layer

Models inherit from `packages/core/db/models/Base.py`.

Important model conventions:

- UUID primary keys use PostgreSQL UUID columns.
- Timestamps are timezone-aware SQLAlchemy columns.
- Enums use `native_enum=False` and store enum values.
- Project-scoped uniqueness is preferred where data belongs to one website/project.

Repositories receive a SQLAlchemy `Session` from callers. They should expose narrow operations
such as `find_by_id`, `find_pending_url_ids`, or `upsert` instead of leaking query code into
API and flow modules.

`pipeline_runs` is the durable execution ledger for API-triggered Prefect pipelines. Status
values, terminal states, transition validation, and sanitized failure helpers live in
`packages/core/pipeline_runs.py`; API services, repositories, and Prefect flows must share that
domain component instead of duplicating state-machine rules.

`pipeline_run_stages` stores the ordered stage lifecycle and stage metrics. The canonical
`project-analysis` run resolves URL/domain settings from the persisted project and executes:

```text
discovery -> HTML crawl -> PDF processing -> page classification -> HTML LLM evaluation
-> PDF LLM evaluation -> page-content aggregation -> project-content aggregation
-> comparison/report snapshot
```

Page-content aggregation consumes saved structured HTML and linked-PDF evaluations, producing a
PDF-group assessment and a combined HTML-plus-PDF result in one LLM request. It never resends raw
HTML or complete PDF Markdown. Project-content aggregation consumes only completed saved page
aggregates from the URL scope selected for that pipeline run.

Gemini calls are rate-limited across the worker process. Provider timeouts and exhausted quota halt
the remaining calls in the batch; downstream aggregates are persisted as waiting/failed and the
pipeline closes with `report_ready=false`. Each PDF evaluation is committed in its own transaction,
so stopping a later document does not discard already completed PDF results.

The admin site-fetch endpoint is a compatibility wrapper: it creates or resolves the project and
then triggers this same deployment. It must not execute crawler or LLM flows inside the API
process.

`infra/db/session.py` provides `get_session()`, which commits on normal exit, rolls back on
exceptions, and closes the session. Be careful not to double-commit accidentally inside nested
helpers.

## Pipeline Layer

Main orchestration flow:

- `services/pipeline/src/flows/geolyse_pipeline_flow.py`

Supporting flows:

- `sitemap_flow.py`: discovers URLs from sitemap or internal links and upserts them.
- `worker_flow.py`: loads pending URL IDs and extracts page content.
- `domain_sample_classification_flow.py`: fetches, parses, and classifies sampled pages.
- `google_maps/google_maps_flow.py`: snapshots Google Maps business data for a project.

Crawler services:

- `crawler/http_client.py`
- `crawler/page_content_extractor.py`
- `crawler/google_maps_client.py`
- `crawler/worker.py`

Pipeline code should be restart-friendly. Prefer storing progress in the DB, keeping tasks small,
and making repeated runs converge instead of duplicating data.

API-triggered flows receive `pipeline_run_id` and synchronize their lifecycle through
`PipelineRunRepository`. Pipeline modules must not import API modules for this; shared execution
tracking belongs in `packages/core`.

## Frontend

The active frontend lives at:

```text
frontend/blogWuerzburg/blog-wuerzburg/
```

It is a Next.js 16 / React 19 app with its own `AGENTS.md`. Follow its local guidance when
touching frontend code. The empty `website-frontend/` directory is not currently the active app.

## Known Project Notes

- `ProjectResponseDto` and the `Project` model should be checked together before API changes;
  stale DTO/test assumptions can drift from model fields.
- `docker-compose.yml` currently contains an inline Google Maps API key. New work should move
  secrets to environment variables instead of extending that pattern.
- Generated caches such as `__pycache__`, `.pytest_cache`, `.mypy_cache`, and `.ruff_cache`
  should not be edited or documented as source.
