from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.URLRepository import URLRepository
from packages.core.db.repositories.URLContentSnapshotRepository import (
    URLContentSnapshotRepository,
    content_preview,
)


@dataclass
class LLMResolvedContext:
    page_previews: list[dict[str, Any]]
    excluded_urls: list[dict[str, str]]

    def to_payload(self) -> dict[str, Any]:
        return {
            "page_previews": self.page_previews,
            "excluded_urls": self.excluded_urls,
        }


class LLMContextResolver:
    def resolve(
        self,
        session: Session,
        project_id: UUID,
        criterion: LLMCriterion,
    ) -> LLMResolvedContext:
        urls = URLRepository.find_by_project(
            session=session,
            project_id=project_id,
        )
        snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(
            session=session,
            url_ids=[url_obj.id for url_obj in urls],
        )

        page_previews: list[dict[str, Any]] = []
        excluded_urls: list[dict[str, str]] = []

        for url_obj in urls:
            inclusion = _to_page_preview(url_obj, snapshots.get(url_obj.id))

            if inclusion is not None:
                page_previews.append(inclusion)
                continue

            excluded_urls.append(
                {
                    "url": url_obj.url,
                    "reason": _exclusion_reason(url_obj),
                }
            )

        return LLMResolvedContext(
            page_previews=page_previews,
            excluded_urls=excluded_urls,
        )


def _to_page_preview(
    url_obj: URL,
    snapshot: URLContentSnapshot | None,
) -> dict[str, Any] | None:
    if url_obj.status != URLStatus.DONE:
        return None

    h1 = snapshot.h1.strip() if snapshot and snapshot.h1 else None
    preview = content_preview(snapshot.text_content if snapshot else None)

    if not h1 and not preview:
        return None

    return {
        "url": url_obj.url,
        "h1": h1,
        "content_preview": preview,
    }


def _exclusion_reason(url_obj: URL) -> str:
    if url_obj.status != URLStatus.DONE:
        return "not_fetched"

    return "missing_content"
