from fastapi import FastAPI

from services.api.src.project.router import router as project_router

app = FastAPI()

app.include_router(project_router)
