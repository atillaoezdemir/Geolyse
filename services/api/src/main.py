import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from services.api.src.ai_pipeline.router import router as ai_pipeline_router
from services.api.src.auth.dependencies import get_current_admin
from services.api.src.auth.config import get_auth_settings
from services.api.src.auth.router import router as auth_router
from services.api.src.health.router import router as health_router
from services.api.src.llm.router import router as llm_router
from services.api.src.pipelines.router import router as pipelines_router
from services.api.src.project.router import router as project_router
from services.api.src.reports.router import router as reports_router
from services.api.src.tasks.router import router as tasks_router
from services.api.src.benchmarks.router import router as benchmarks_router
from services.api.src.copilot.router import router as copilot_router
from services.api.src.copilot.services import validate_help_catalog


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_auth_settings()
    validate_help_catalog()
    yield


docs_enabled = os.getenv("API_DOCS_ENABLED", "true").strip().lower() in {"1", "true", "yes"}
app = FastAPI(
    docs_url="/docs" if docs_enabled else None,
    redoc_url="/redoc" if docs_enabled else None,
    openapi_url="/openapi.json" if docs_enabled else None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ALLOWED_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000,"
            "http://localhost:3001,http://127.0.0.1:3001",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(health_router)

protected = [Depends(get_current_admin)]
app.include_router(ai_pipeline_router, dependencies=protected)
app.include_router(project_router, dependencies=protected)
app.include_router(reports_router, dependencies=protected)
app.include_router(llm_router, dependencies=protected)
app.include_router(pipelines_router, dependencies=protected)
app.include_router(tasks_router, dependencies=protected)
app.include_router(benchmarks_router, dependencies=protected)
app.include_router(copilot_router, dependencies=protected)
