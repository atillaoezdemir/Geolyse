from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from core.logging import get_logger
from pipelines.db.models import URLModel

logger = get_logger(__name__)


class URLRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert(self, url: str, lastmod: Optional[datetime] = None) -> URLModel:
        obj = self.db.query(URLModel).filter_by(url=url).first()

        if obj is None:
            obj = URLModel(
                url=url,
                lastmod=lastmod,
                status="pending",
                updated_at=datetime.utcnow(),
            )
            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)

            logger.info(
                "url_inserted",
                extra={"url": url, "status": obj.status},
            )
            return obj

        if lastmod and obj.lastmod != lastmod:
            obj.lastmod = lastmod
            obj.status = "pending"
            obj.updated_at = datetime.utcnow()

            self.db.commit()
            self.db.refresh(obj)

            logger.info(
                "url_updated",
                extra={"url": url, "status": obj.status},
            )
            return obj

        logger.debug(
            "url_unchanged",
            extra={"url": url, "status": obj.status},
        )
        return obj

    def get_pending(self, limit: int = 50) -> list[URLModel]:
        return (
            self.db.query(URLModel)
            .filter(URLModel.status == "pending")
            .limit(limit)
            .all()
        )

    def mark_processing(self, obj: URLModel) -> None:
        obj.status = "processing"
        obj.updated_at = datetime.utcnow()

        self.db.commit()

        logger.info(
            "url_processing",
            extra={"url": obj.url, "status": obj.status},
        )

    def mark_done(self, obj: URLModel) -> None:
        obj.status = "done"
        obj.last_crawled = datetime.utcnow()
        obj.error = None
        obj.updated_at = datetime.utcnow()

        self.db.commit()

        logger.info(
            "url_done",
            extra={"url": obj.url, "status": obj.status},
        )

    def mark_failed(self, obj: URLModel, error: str) -> None:
        obj.status = "failed"
        obj.retry_count = (obj.retry_count or 0) + 1
        obj.error = error
        obj.updated_at = datetime.utcnow()

        self.db.commit()

        logger.error(
            "url_failed",
            extra={
                "url": obj.url,
                "status": obj.status,
                "retry_count": obj.retry_count,
                "error": error,
            },
        )