from fastapi import APIRouter, HTTPException
import asyncio
from core.dependencies.dependencies import check_dependencies

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/ready")
async def ready():
    try:
        await asyncio.wait_for(check_dependencies(), timeout=2)
        return {"status": "ready"}

    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))