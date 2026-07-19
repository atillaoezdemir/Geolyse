from __future__ import annotations

from fastapi import APIRouter, HTTPException

from services.api.src.crawl.schemas import PagePreviewResponseDto
from services.api.src.crawl.services import get_page_previews_by_run_id

router = APIRouter(tags=["Crawl Exports"])


@router.get(
    "/runs/{run_id}/page-previews",
    response_model=list[PagePreviewResponseDto],
    summary="Export LLM page previews for a crawl run",
)
def get_run_page_previews(run_id: str) -> list[PagePreviewResponseDto]:
    previews = get_page_previews_by_run_id(run_id)

    if previews is None:
        raise HTTPException(status_code=404, detail="Crawl run not found")

    return previews
