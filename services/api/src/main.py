from fastapi import FastAPI

from services.api.src.health.router import router as health_router
from services.api.src.project.router import router as project_router
from services.api.src.tenant.router import router as tenant_router
from services.api.src.url.router import router as url_router


app = FastAPI(
    title="Project Geolyse API",
    description="API for managing tenants, projects and crawled URLs.",
    version="0.1.0",
    contact={
        "name": "Project Geolyse",
    },
)

app.include_router(health_router)
app.include_router(tenant_router)
app.include_router(project_router)
app.include_router(url_router)