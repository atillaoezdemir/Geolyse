# GEOlyse Current Runtime Assessment

This assessment was written before the AWS CDK stack so the infrastructure mirrors the current Docker architecture instead of treating the FastAPI backend as the whole system.

## Current Docker Services

1. `frontend`
   - Image: built from `frontend/geoAnalysis/Dockerfile`.
   - Runtime: Next.js on port `3000`.
   - Public local port: `3000:3000`.
   - Environment: `NEXT_PUBLIC_API_URL=http://localhost:8000`, `WATCHPACK_POLLING=true`.

2. `api`
   - Image: built from the root `Dockerfile`.
   - Runtime: `uvicorn services.api.src.main:app --host 0.0.0.0 --port 8000`.
   - Public local port: `8000:8000`.
   - Depends on: `prefect`.
   - Uses `DATABASE_URL` for the GEOlyse application database.
   - Uses `PREFECT_API_URL=http://prefect:4200/api` to trigger deployments and read/cancel flow-run state.

3. `prefect`
   - Image: `prefecthq/prefect:2.16.6`.
   - Runtime: `prefect server database upgrade -y` then `prefect server start --host 0.0.0.0`.
   - Public local port: `4200:4200`.
   - Environment: `PREFECT_UI_API_URL=http://localhost:4200/api`.
   - Persistence: built-in Prefect SQLite state under `/root/.prefect`, backed by the Docker volume `prefect_data`.

4. `worker`
   - Image: built from the root `Dockerfile`.
   - Runtime: waits for `/api/health`, creates a `default-pool` process work pool, runs `prefect deploy --all`, then starts `prefect worker start --pool default-pool`.
   - Depends on: `prefect`.
   - Environment: `PREFECT_API_URL=http://prefect:4200/api`, `PREFECT_RESULTS_PERSIST_BY_DEFAULT=true`, `DATABASE_URL`, Gemini/LLM tuning variables, and pipeline batch sizing variables.
   - Persistence: Prefect result storage under `/root/.prefect/storage`, backed by the Docker volume `prefect_results`.

## Prefect Behavior

- FastAPI communicates with Prefect by importing `prefect.deployments.run_deployment` and by using direct HTTP calls to `PREFECT_API_URL` for status synchronization and cancellation.
- The worker communicates with Prefect Server through `PREFECT_API_URL=http://prefect:4200/api`.
- The configured work pool type is `process`, from `prefect work-pool create default-pool --type process` and `prefect.yaml`.
- The worker executes GEO pipeline runs inside its own application container process. It does not need Docker-in-Docker for the current setup.
- `prefect.yaml` declares Prefect `2.16.6`; `pyproject.toml` pins `prefect = ^2.16`.

## Databases

- GEOlyse application data uses `DATABASE_URL`. The repository currently expects this to point at a hosted PostgreSQL database; there is no application database container in `docker-compose.yml`.
- Prefect currently uses its built-in SQLite persistence in `/root/.prefect`, persisted locally by the `prefect_data` Docker volume.
- On AWS, the Prefect SQLite file must not live only on ephemeral Fargate storage. The CDK design provisions one PostgreSQL instance and expects two logical databases:
  - `geolyse` for application data and Alembic migrations.
  - `prefect` for Prefect orchestration state and Prefect-managed migrations.
- ECS startup commands compose `DATABASE_URL` and `PREFECT_API_DATABASE_CONNECTION_URL` from the RDS endpoint plus the generated RDS password secret. The generated password excludes URI-reserved characters used by these URLs. This keeps credentials out of source and avoids pre-creating URL secrets before the RDS endpoint exists.
- When `database.mode=external`, API, Worker, and the Alembic migration task use the selected external application database. Prefect Server and Prefect database initialization remain on the CDK-managed RDS and its separate `prefect` logical database.
- Alembic is no longer part of normal FastAPI startup. AWS uses an explicit `GeoLyseMigrationTask` so schema changes run once, against `geolyse`, before services are started or restarted.

## Ports

- Frontend: `3000`.
- FastAPI: `8000`.
- Prefect Server: `4200`.
- PostgreSQL: `5432`.

## Network Access Requirements

- Needs public inbound access:
  - Frontend.
  - FastAPI API endpoints used by the browser.

- Should remain private:
  - Prefect Server API, unless a deliberate temporary development access path is added.
  - Prefect Worker.
  - PostgreSQL.

- Needs outbound internet access:
  - Frontend for package/runtime calls only if the app performs server-side external requests.
  - FastAPI for external APIs if configured.
  - Prefect Worker for crawling websites, downloading HTML/PDFs, and calling LLM APIs.
  - Prefect Server to reach PostgreSQL and for normal image/runtime needs.

## Environment Variables Connecting Components

- `DATABASE_URL`: GEOlyse app database URL, used by API, worker, Alembic, and pipeline code.
- `PREFECT_API_URL`: API and worker endpoint for the Prefect Server API.
- `PREFECT_UI_API_URL`: Prefect Server UI/API URL setting.
- `PREFECT_API_DATABASE_CONNECTION_URL`: Prefect Server database connection URL when using PostgreSQL persistence on AWS.
- `PREFECT_API_DATABASE_PASSWORD`: password templated into Prefect's PostgreSQL connection URL.
- AWS-only helper variables before URL export: `DB_HOST`, `DB_NAME`, `DB_USERNAME`, `DB_PASSWORD`.
- `PROJECT_ANALYSIS_DEPLOYMENT_NAME`: FastAPI deployment name, defaulting to `project-analysis-flow/project-analysis`.
- `PYTHONPATH`: `/app/services/pipeline/src:/app` in API and worker.
- `AUTH_JWT_SECRET`, `AUTH_REFRESH_COOKIE_SECURE`, `API_DOCS_ENABLED`, `CORS_ALLOWED_ORIGINS`.
- Gemini variables: `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS`, `GEMINI_RETRY_COUNT`, `GEMINI_MIN_REQUEST_INTERVAL_SECONDS`, `GEMINI_INPUT_USD_PER_MILLION_TOKENS`, `GEMINI_OUTPUT_USD_PER_MILLION_TOKENS`.
- Pipeline batch variables: `PAGE_AGGREGATION_BATCH_SIZE`, `HTML_LLM_PAGE_BATCH_SIZE`.

## Docker Volumes And AWS Mapping

- `frontend_node_modules`: local development convenience. Not needed in AWS images.
- `prefect_data`: local Prefect SQLite and orchestration state. Replaced by the `prefect` PostgreSQL database on AWS.
- `prefect_results`: local Prefect result storage. The current AWS baseline keeps the worker stateless and does not preserve local result files across task replacement. If durable Prefect result artifacts become required, add S3-backed result storage explicitly.

## AWS Baseline

- Java AWS CDK v2 under `infra/`.
- ECS/Fargate services:
  - `ApiService`
  - `FrontendService`
  - `PrefectServerService`
  - `PrefectWorkerService`
- One public ALB shared by frontend and API path routing.
- Cloud Map private service discovery for `prefect.geolyse.local`.
- One PostgreSQL RDS instance with separate `geolyse` and `prefect` logical databases.
- A two-phase fresh deployment uses `services.enabled=false` in `infra/application.properties` to create infrastructure and one-off task definitions while keeping long-running services at desired count `0`; the Prefect database init task and GEOlyse migration task run before services are enabled.
- The API and worker reuse the root Python application image with different commands.
- The frontend uses `frontend/geoAnalysis/Dockerfile.aws` for a production Next.js build; local Docker Compose still uses `frontend/geoAnalysis/Dockerfile`.
- No NAT Gateway by default. Fargate tasks run in public subnets with public IPs for outbound internet access, but security groups allow inbound traffic only from the ALB or other internal service security groups.
- Separate CloudWatch log groups for API, frontend, Prefect Server, and Prefect Worker.
