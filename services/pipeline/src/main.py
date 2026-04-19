from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from api.v1.router import api_router
from api.v1.health import router as health_router

from core.logging.config import setup_logging
from core.logging.logger import get_logger
from core.logging.enums import LogLevel

setup_logging(LogLevel.INFO)
logger = get_logger(__name__)


app = FastAPI(title="Pipeline Service")



@app.on_event("startup")
async def startup_event():
    logger.info(
        "application_startup",
        extra={"event": "startup"}
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "unhandled_exception",
        extra={
            "path": request.url.path,
            "error": str(exc),
        },
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
    )


# Routers

# Business API
app.include_router(api_router, prefix="/api/v1")

# Health endpoint
app.include_router(health_router)