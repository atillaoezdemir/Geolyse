<p align="center">
  <img src="frontend/geoAnalysis/public/brand/geolyse-icon.png" alt="GEOlyse" width="96">
</p>

<h1 align="center">GEOlyse</h1>

<p align="center">
  <strong>Generative Engine Optimization (GEO) analysis for university websites</strong><br>
  Is your institution's knowledge visible and citable in AI answers from ChatGPT, Perplexity and Gemini?
</p>

---

## About

Generative search engines no longer return lists of links. They summarize many sources into one
answer. Whatever is clear, well-sourced and citable becomes visible there. Classic SEO measures
how easy a page is to find. **GEO** measures whether a page is *cited* in generative answers.

GEOlyse crawls a university website, including its PDF documents, and evaluates the content with
an LLM against six GEO criteria. The results are a GEO score, the gaps it found and prioritized
recommendations, so departments, communications teams and leadership can act on them.

This project was built as a student project at the
**Technische Hochschule Würzburg-Schweinfurt (THWS)**, supervised by Prof. Dr. Isabel John
and Prof. Dr. Peter Braun. The full project report (German) is in
[`GEOlyse-Projektdokumentation.pdf`](GEOlyse-Projektdokumentation.pdf).

## How It Works

```
Discovery ──▶ Content Extraction ──▶ PDF & OCR ──▶ LLM Evaluation ──▶ Synthesis
sitemap &     clean HTML,            read PDFs,     score content      aggregate scores,
internal      structured             OCR scanned    against six GEO    find gaps, prioritize
links         extraction             pages          criteria           recommendations
```

Each analysis runs as a Prefect pipeline, and its progress can be followed in the project history.

## Features

- **Configurable crawling:** discovers URLs through sitemaps and internal links, limited to chosen domains and paths
- **HTML and PDF analysis:** extracts and cleans content, with OCR for scanned documents
- **LLM-based scoring** with Google Gemini, using six GEO criteria such as coverage, evidence and coherence
- **Page audits:** rule-based checks for each page
- **Reports:** formal reports exported as PDF, plus benchmarks
- **Copilot assistant:** a context-aware help panel inside the app
- **Bilingual web app** (German and English) with dashboards and charts

## Tech Stack

| Area | Technologies |
|------|--------------|
| Backend API | Python 3.12, FastAPI, SQLAlchemy, Alembic, PostgreSQL |
| Pipelines | Prefect 2, BeautifulSoup, WeasyPrint |
| AI | Google Gemini |
| Frontend | Next.js 16, React 19, Tailwind CSS, Recharts, D3, next-intl |
| Infrastructure | Docker Compose, AWS CDK (Java): ECS, RDS, SES, Secrets Manager |
| Quality | Ruff, MyPy, pytest, Vitest, pre-commit |

## Repository Layout

```
services/api/       FastAPI app: auth, projects, pipelines, reports, copilot, benchmarks
services/pipeline/  Prefect flows: crawler, sitemap, classification, LLM scoring, audits
packages/core/      shared SQLAlchemy models, repositories and logging
migrations/         Alembic migrations
frontend/           Next.js web app (frontend/geoAnalysis)
infra/              AWS CDK deployment
tests/              pytest suite
docs/               architecture notes, validation, brochure
```

## Team

- Yusuf Colak
- Samet Avcı
- Umut Avcı
- Atilla Özdemir

**Supervised by** Prof. Dr. Isabel John and [Prof. Dr. Peter Braun](https://github.com/braunpet)
(THWS).

## License

Released under the [MIT License](LICENSE).

## Notes on This Repository

- This is a public copy of the original repository on the THWS GitLab, and it includes the full commit history.
- Credentials and deployment-specific identifiers were replaced with placeholders throughout the
  history. Examples are the AWS account ID and the database host. `infra/application.properties`
  therefore cannot be deployed as it is.
- The original CI ran on GitLab. No GitHub Actions workflows are set up.
- To run the project you need your own PostgreSQL database and your own Gemini API key. See the setup steps below.

---

# Developer Guide

The rest of this document is the development guide the team used during the project.

## Agent / Vibe Coding Docs

Start with `AGENTS.md` for repository-wide coding instructions.

- `docs/ARCHITECTURE.md` maps the backend, pipeline, database, and frontend boundaries.
- `docs/PYTHON_PIPELINE_PRACTICES.md` captures Python pipeline, Prefect, SQLAlchemy, Alembic,
  and testing practices.
- `CLAUDE.md`, `GEMINI.md`, and `.github/copilot-instructions.md` point tool-specific agents
  back to the canonical guidance.

---

# 1. Getting Started

## Requirements

- Docker Desktop
- Git

---

## Initial Setup

Create a local `.env` file before starting Docker. Keep real values out of git.

The project has no local database. `DATABASE_URL` points at the hosted PostgreSQL instance and
is the single source every environment reads. Ask the team for the connection string; choose a
URL-safe password (letters, numbers, `_`, and `-`) so it does not need percent encoding.

Example `.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://user:CHANGE_ME@database.example.com:5432/app?sslmode=require

AUTH_JWT_SECRET=PASTE_OPENSSL_OUTPUT_HERE
AUTH_REFRESH_COOKIE_SECURE=false
CORS_ALLOWED_ORIGINS=http://localhost:3000
API_DOCS_ENABLED=true

# Optional pipeline recovery tuning (defaults shown)
PIPELINE_RECONCILE_BATCH_SIZE=100
PIPELINE_HEARTBEAT_SECONDS=60
PIPELINE_RUNNING_STALE_SECONDS=600
PIPELINE_QUEUED_STALE_SECONDS=1800
PIPELINE_EMAIL_NOTIFICATIONS_ENABLED=false
```

Generate `AUTH_JWT_SECRET` once, then paste the output into `.env`:

```bash
openssl rand -hex 32
```

`AUTH_JWT_SECRET` must not be empty and must contain at least 32 bytes. Do not commit `.env`.
In production, set `AUTH_REFRESH_COOKIE_SECURE=true`, serve the frontend and API over HTTPS,
restrict `CORS_ALLOWED_ORIGINS` to the exact frontend origin, and keep
`API_DOCS_ENABLED=false` unless the interactive API documentation is intentionally exposed.

```bash
git clone https://github.com/atillaoezdemir/Geolyse.git
cd Geolyse
docker compose up --build
```

The API container runs `alembic upgrade head` against `DATABASE_URL` automatically before
starting Uvicorn, so a new checkout needs no database setup step.

### Running with your own database

Outside the original team there is no shared database. Point `DATABASE_URL` at any PostgreSQL 16
instance you control, for example a local container:

```bash
docker run -d --name geolyse-db -e POSTGRES_USER=geolyse -e POSTGRES_PASSWORD=geolyse \
  -e POSTGRES_DB=geolyse -p 5432:5432 postgres:16
```

```dotenv
DATABASE_URL=postgresql+psycopg://geolyse:geolyse@host.docker.internal:5432/geolyse
GEMINI_API_KEY=your-gemini-api-key
```

On startup the API runs `alembic upgrade head` against an empty database. When the API is ready,
create the admin account with the command in [Create the single admin account](#create-the-single-admin-account).
See `.env.example` for all available settings.

---

## Before You Start: The Database Is Shared

*This section describes how the original team worked.*

There is no local database. `DATABASE_URL` points at one hosted PostgreSQL instance that the
whole team uses, so everything you run lands in the same place as everyone else's work.

- Crawls, LLM evaluations, page audits and recommendation changes are written for everyone.
  Deleting a project deletes it for the team.
- Migrations run automatically when the `api` container starts. Merging a migration means the
  next person who starts the stack applies it to the shared database. Review migrations with
  that in mind, and do not run `alembic downgrade` unless the team agreed to it.
- Never create or alter tables outside Alembic. Tables added by hand have already cost this
  project a broken Alembic history once.
- There is a single admin account. Get the password from the team's password manager; resetting
  it signs everyone out.
- The Gemini quota is shared as well, so parallel evaluation runs will hit rate limits.

Only these stay on your machine, and all of them are disposable:

| Volume | Contents |
|--------|----------|
| `prefect_postgres_data` | Prefect run history and work pools (PostgreSQL) |
| `prefect_results` | Persisted Prefect task results |
| `frontend_node_modules` | Frontend packages, when using the `frontend` container |

Your `.env` holds shared credentials. Never commit it.

## Services

| Service     | URL                        |
|-------------|----------------------------|
| API         | http://localhost:8000      |
| API Docs    | http://localhost:8000/docs |
| Prefect UI  | http://localhost:4200      |
| Frontend    | http://localhost:3000      |

---

# 2. Development Workflow

## Restart Containers

```bash
docker compose down
docker compose up --build
```

---

## Full Reset

```bash
docker compose down -v
docker compose up --build
```

`docker compose down -v` removes the local volumes: Prefect run history and the frontend's
installed packages. The application database is hosted and is not affected.

---

# 3. Database & Alembic

## Check migration state

When the API container is running:

```bash
docker compose exec api alembic current
docker compose exec api alembic heads
docker compose exec api alembic check
```

The current revision should match the revision marked `(head)`, and `alembic check` should
report no new operations.

`alembic check` compares the models with the connected database, so run it against a throwaway
database built from the migration history rather than the shared one:

```bash
docker run -d --rm --name schema-check -e POSTGRES_USER=check -e POSTGRES_PASSWORD=check \
  -e POSTGRES_DB=check -p 55432:5432 postgres:16
DATABASE_URL=postgresql+psycopg://check:check@localhost:55432/check poetry run alembic upgrade head
DATABASE_URL=postgresql+psycopg://check:check@localhost:55432/check poetry run alembic check
docker rm -f schema-check
```

A model change that has no migration fails the second command.

## Apply migrations

`DATABASE_URL` is the single application database source for the API, Alembic, pipeline flows,
and workers. It points at the hosted PostgreSQL instance, which every environment shares, so a
migration applied from one machine is applied for everyone. Prefect does not use it.

The API image applies migrations automatically at startup. To apply them explicitly while the API
container is running:

```bash
docker compose exec api alembic upgrade head
```

If the API container cannot start because a migration failed, run Alembic in a one-off container:

```bash
docker compose run --rm api alembic upgrade head
```

Then start the API again:

```bash
docker compose up -d api
```

## Create a new migration

```bash
docker compose exec api alembic revision --autogenerate -m "describe_change"
```

Always review the generated file under `migrations/versions/`, confirm its `down_revision`, and
verify both the migration and ORM metadata before committing:

```bash
docker compose exec api alembic check
docker compose exec api alembic upgrade head
```

## Create the single admin account

There is no registration endpoint or registration page. The database enforces a single admin
account. Create it interactively only after migrations are at the current head:

```bash
docker compose exec api python -m services.api.src.auth.create_admin create --username admin
```

The command asks for the password twice without printing it. Passwords must contain between 12 and
1024 characters. A second `create` command is rejected by both the CLI and the database singleton
constraint.

To replace the admin password, increment its JWT token version, and revoke every active session:

```bash
docker compose exec api python -m services.api.src.auth.create_admin set-password --username admin
```

For a Poetry-based local setup, apply the migration and run the same CLI module locally:

```bash
set -a; source .env; set +a
poetry run alembic upgrade head
poetry run python -m services.api.src.auth.create_admin create --username admin
```

## Database Access

There is no database container. Connect with any PostgreSQL client using `DATABASE_URL`, or from
inside the API container:

```bash
docker compose exec api python -c "
from sqlalchemy import text
from infra.db.session import get_session
with get_session() as session:
    print(session.execute(text('select current_database()')).scalar())
"
```

Prefect keeps only its own run bookkeeping in its separate PostgreSQL database on the
`prefect_postgres_data` volume. It does not use `DATABASE_URL`. Set a unique, URL-safe
`PREFECT_DB_PASSWORD` in `.env` before starting the stack. Removing that volume clears
flow-run history and nothing else; the worker re-registers its deployments on the next start.

---

# 4. Local Development (Poetry)

## Install Poetry

```bash
pip install poetry
```

---

## Install Dependencies

```bash
poetry install
```

---

## Activate Virtual Environment

```bash
poetry shell
```

---

## Run API Locally

```bash
uvicorn services.api.src.main:app --reload
```

---

# 5. IntelliJ / PyCharm Setup

## Configure Interpreter

1. Go to Settings → Python Interpreter
2. Add Interpreter
3. Select Existing Environment:

```
<project>/.venv/bin/python
```

If not available:

```bash
poetry config virtualenvs.in-project true
poetry install
```

---

# 6. Dependency Management

## Add Dependency

```bash
poetry add fastapi
```

## Add Dev Dependency

```bash
poetry add --group dev pytest
```

---

## Update Lock File

```bash
poetry lock
```

---

## Rebuild Docker (if dependencies changed)

```bash
docker compose build
```

---

# 7. Code Quality

## Ruff (lint)

```bash
poetry run ruff check .
```

## Fix issues

```bash
poetry run ruff check . --fix
```

---

## MyPy

```bash
poetry run mypy .
```

---

## Install pre-commit

```bash
poetry run pre-commit install
```

---

## Run manually

```bash
poetry run pre-commit run --all-files
```

---

# 8. CI / PR Process

On the original GitLab repository, every merge request ran:

- Ruff
- MyPy
- Tests

This GitHub copy has no CI configured.

---

# 9. Prefect

## UI

http://localhost:4200

---

## Worker

Runs automatically inside container.

---

## Run Flow (example)

```bash
docker compose exec api python services/pipeline/flow.py
```

---

# 10. Project Structure

See [Repository Layout](#repository-layout) above and `docs/ARCHITECTURE.md`.

---

## Run Tests

```bash
poetry run pytest -v
```
