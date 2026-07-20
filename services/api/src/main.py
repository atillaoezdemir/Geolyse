from fastapi import FastAPI

from services.api.src.crawl.router import router as crawl_router
from services.api.src.llm.router import router as llm_router
from services.api.src.pipelines.router import router as pipelines_router
from services.api.src.project.router import router as project_router

app = FastAPI()

app.include_router(project_router)
app.include_router(crawl_router)
app.include_router(llm_router)
app.include_router(pipelines_router)
