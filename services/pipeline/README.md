# Pipeline Service

## Overview

The pipeline service is a FastAPI application responsible for executing and managing data processing pipelines.
It is designed to be modular, extensible, and deployment-ready.

---

## Project Structure

```
services/pipeline/
├── src/
│   ├── main.py
│   ├── api/
│   ├── core/
│   └── pipelines/
├── pyproject.toml
├── poetry.lock
├── run.sh
├── deploy.sh
├── Dockerfile
└── README.md
```

---

## Local Development

### Setup

```
cd services/pipeline
poetry install
```

---

### Run Application

```
./run.sh
```

The script performs:

- Installs dependencies via Poetry
- Loads environment variables from `.env`
- Starts the FastAPI application with hot reload

Or manually:

```
poetry run uvicorn main:app --reload --host 0.0.0.0 --port 8000 --app-dir src
```

---

### Access

```
http://localhost:8000
http://localhost:8000/docs
http://localhost:8000/health
http://localhost:8000/ready
```

---

## Environment Configuration

Configuration is loaded from `.env`.

Example:

```
APP_NAME=pipeline
ENV=dev
LOG_LEVEL=info
DB_URL=postgresql://user:password@localhost:5432/pipeline
```

---

## Docker

### Build Image

```
docker build -t pipeline .
```

### Run Container

```
docker run -d --name pipeline -p 8000:8000 pipeline
```

---

## Deployment

Deployment is handled via script:

```
./deploy.sh
```

The script performs:

- Pull latest image
- Stop and remove existing container
- Start a new container

---

## Logging

The application uses structured JSON logging.

- Logs are written to stdout
- Compatible with Docker logging
- Supports log levels (INFO, ERROR)

View logs:

```
docker logs -f pipeline
```

---

## Pipelines

Pipelines are modular and located under:

```
src/pipelines/
```

Each pipeline should be implemented as an isolated module.

---

## Development Notes

- Uses `src/` layout
- Dependency management via Poetry
- Centralized configuration via Pydantic
- Logging is handled in `core/logging`
- Designed for CI/CD and scalable deployments