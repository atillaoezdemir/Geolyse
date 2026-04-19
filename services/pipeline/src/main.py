from fastapi import FastAPI
from api.v1.router import api_router
from api.v1.health import router as health_router

app = FastAPI()

# business endpoints
app.include_router(api_router, prefix="/api/v1")

app.include_router(health_router)