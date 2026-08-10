from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from services.api.src.ai_pipeline.router import router as ai_pipeline_router
from services.api.src.crawl.router import router as crawl_router
from services.api.src.llm.router import router as llm_router
from services.api.src.pipelines.router import router as pipelines_router
from services.api.src.project.router import router as project_router
from services.api.src.reports.router import router as reports_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ai_pipeline_router)
app.include_router(project_router)
app.include_router(reports_router)
app.include_router(crawl_router)
app.include_router(llm_router)
app.include_router(pipelines_router)
