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

# 1. Getting Started

## Requirements

- Docker Desktop
- Git

---

## Initial Setup

```bash
git clone <repo-url>
cd project-geolyse
docker compose up --build
```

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

---

# 3. Database & Alembic

## Create Migration

```bash
docker compose exec api alembic revision --autogenerate -m "init"
```

## Apply Migration

```bash
docker compose exec api alembic upgrade head
```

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

# Important Notes

## Docker vs Local

- Docker: production-like environment
- Poetry: local development

---

## Database Port

- Host: 5433
- Container: 5432

---

## Prefect Database

Prefect uses PostgreSQL.
SQLite is not used due to locking issues.

---

# 11. Recommended Development Order

1. Create model (SQLAlchemy)
2. Create migration
3. Apply migration
4. Implement API endpoint
5. Create Prefect flow
6. Flow writes to DB
7. API reads from DB

---

# Goal

- Fast development
- Minimal boilerplate
- Production-like setup
- Optimized for small teams

---

# Status

- API ready
- Database ready
- Prefect ready
- Worker ready
- Docker ready

System is fully operational.
