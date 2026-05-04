from fastapi import FastAPI

from services.api.src.project.router import router

app = FastAPI()

app.include_router(router)
