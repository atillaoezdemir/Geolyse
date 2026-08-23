from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from crawler.http_client import HTTPClient
from crawler.page_content_extractor import EXTRACTOR_VERSION, extract_page_content
from packages.core.db.models.URL import URL
from packages.core.db.repositories.URLContentSnapshotRepository import URLContentSnapshotRepository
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

            page_extract = extract_page_content(html=fetched_page.content)
            snapshot, created = URLContentSnapshotRepository.create_if_changed(
                session=self.db,
                url_id=obj.id,
                raw_html=fetched_page.content,
                text_content=page_extract.text_content,
                h1=page_extract.h1,
                title=page_extract.title,
                source_hash=hashlib.sha256(fetched_page.raw_content).hexdigest(),
                final_url=fetched_page.final_url,
                status_code=fetched_page.status_code,
                content_type=fetched_page.content_type,
                content_length=len(fetched_page.raw_content),
                etag=fetched_page.etag,
                last_modified=fetched_page.last_modified,
                fetched_at=datetime.now(timezone.utc),
                extractor_version=EXTRACTOR_VERSION,
            )

            logger.info(
                "page_extract_saved",
                extra={
                    "url": obj.url,
                    "final_url": fetched_page.final_url,
                    "status_code": fetched_page.status_code,
                    "content_type": fetched_page.content_type,
                    "h1": page_extract.h1,
                    "word_count": len(page_extract.text_content.split()),
                    "snapshot_id": str(snapshot.id),
                    "snapshot_created": created,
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
