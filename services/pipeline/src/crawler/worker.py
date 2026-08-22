from __future__ import annotations

from sqlalchemy.orm import Session

from crawler.http_client import HTTPClient
from crawler.page_content_extractor import extract_page_content
from packages.core.db.models.URL import URL
from packages.core.db.repositories.URLRepository import URLRepository
from packages.core.logging import get_logger


logger = get_logger(__name__)


class Worker:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.client = HTTPClient()

    async def process(self, obj: URL) -> bool:
        try:
            URLRepository.mark_processing(
                session=self.db,
                url_obj=obj,
            )

            fetched_page = await self.client.fetch(obj.url)

            page_extract = extract_page_content(
                html=fetched_page.content,
                max_words=500,
            )

            URLRepository.store_page_extract(
                session=self.db,
                url_obj=obj,
                h1=page_extract.h1,
                first_500_words=page_extract.first_500_words,
            )

            logger.info(
                "page_extract_saved",
                extra={
                    "url": obj.url,
                    "final_url": fetched_page.final_url,
                    "status_code": fetched_page.status_code,
                    "content_type": fetched_page.content_type,
                    "h1": page_extract.h1,
                    "word_count": len(page_extract.first_500_words.split()),
                },
            )

            URLRepository.mark_done(
                session=self.db,
                url_obj=obj,
            )
            return True

        except Exception as exc:
            logger.exception(
                "fetch_failed",
                extra={
                    "url": obj.url,
                    "error": str(exc),
                },
            )

            URLRepository.mark_failed(
                session=self.db,
                url_obj=obj,
                error=str(exc),
            )
            return False
