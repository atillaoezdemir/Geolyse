# Project Geolyse

Minimal, fast-to-develop backend and orchestration setup.

## Tech Stack

- API: FastAPI
- Orchestration: Prefect
- DB: PostgreSQL
- ORM: SQLAlchemy
- Migrations: Alembic
- Dependency Management: Poetry
- Linting: Ruff
- Type Checking: MyPy
- Git Hooks: pre-commit
- Containerization: Docker

---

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

For the standard Docker setup, use the existing application database name `app`, the Prefect
database name `prefect`, and one PostgreSQL role. Choose a URL-safe password (letters, numbers,
`_`, and `-`) so it does not need percent encoding inside connection URLs.

Example `.env`:

```dotenv
POSTGRES_USER=user
POSTGRES_PASSWORD=CHANGE_ME
POSTGRES_DB=app

DATABASE_URL=postgresql+psycopg://user:CHANGE_ME@db:5432/app
PREFECT_API_DATABASE_CONNECTION_URL=postgresql+asyncpg://user:CHANGE_ME@db:5432/prefect

AUTH_JWT_SECRET=PASTE_OPENSSL_OUTPUT_HERE
AUTH_REFRESH_COOKIE_SECURE=false
CORS_ALLOWED_ORIGINS=http://localhost:3000
API_DOCS_ENABLED=true

GOOGLE_MAPS_API_KEY=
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
git clone <repo-url>
cd project-geolyse
docker compose up --build
```

On the first startup, PostgreSQL creates the `app` database from `POSTGRES_DB`, and
`docker/postgres/init/01-create-databases.sql` creates the separate `prefect` database. The API
container runs `alembic upgrade head` automatically before starting Uvicorn.

---

## Services

| Service     | URL                        |
|-------------|----------------------------|
| API         | http://localhost:8000      |
| API Docs    | http://localhost:8000/docs |
| Prefect UI  | http://localhost:4200      |
| PostgreSQL  | localhost:5433             |

---

## Internal Container Connections

| Service → DB |
|--------------|
| host: db     |
| port: 5432   |

---

# 2. Development Workflow

## Restart Containers

```bash
docker compose down
docker compose up --build
```

---

## Full Reset (including DB)

```bash
docker compose down -v
docker compose up --build
```

Warning: `docker compose down -v` permanently removes the local PostgreSQL volume and all project
and Prefect data. It is intended only for disposable local environments.

---

# 3. Database & Alembic

## Check migration state

When the API container is running:

```bash
docker compose exec api alembic current
docker compose exec api alembic heads
docker compose exec api alembic check
```

The current revision should match the revision marked `(head)`.

## Apply migrations

`DATABASE_URL` is the single application database source for the API, Alembic, pipeline flows, and
workers. It may point to local PostgreSQL or a remote SSL-enabled PostgreSQL service. The Prefect
server metadata database remains independently configured through
`PREFECT_API_DATABASE_CONNECTION_URL`.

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

## Existing PostgreSQL volumes

`POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` only initialize a new PostgreSQL volume.
Changing them in `.env` does not rename roles, change passwords, or create databases inside an
existing volume.

Inspect an existing volume without deleting data:

```bash
docker compose exec db psql -U user -d template1 -c '\du'
docker compose exec db psql -U user -d template1 -c '\l'
docker compose exec db psql -U user -d app -c '\dt'
```

For the current project layout, connection URLs should point the API to `app` and Prefect to
`prefect`. If PostgreSQL reports `role "postgres" does not exist` or
`database "geolyse" does not exist`, do not create arbitrary replacement databases first. Use the
role and database returned by the commands above, then make all `.env` URLs consistent with them.

To change the existing `user` role password while preserving data:

```bash
docker compose exec db psql -U user -d template1
```

Then run `\password user`, exit with `\q`, update `POSTGRES_PASSWORD`, `DATABASE_URL`,
`LOCAL_DATABASE_URL`, and `PREFECT_API_DATABASE_CONNECTION_URL` with the same password, and recreate
the affected services with `docker compose up -d --build`.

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

On pull request:

- Ruff runs
- MyPy runs
- Tests run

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

```
project-geolyse/
│
├── services/
│   ├── api/
│   │   └── src/
│   │       ├── main.py
│   │       ├── routes/
│   │       ├── models/
│   │       └── db/
│   │
│   └── pipeline/
│       └── flows/
│
├── migrations/
├── pyproject.toml
├── poetry.lock
├── docker-compose.yml
└── Dockerfile
```

---

## Database Port

- Host: 5433
- Container: 5432

---


## Run Tests

- poetry run pytest tests/api/ -v
