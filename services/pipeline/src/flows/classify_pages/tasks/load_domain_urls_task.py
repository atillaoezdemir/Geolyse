from __future__ import annotations

from typing import cast
from urllib.parse import urlparse
from uuid import UUID

from prefect import get_run_logger, task

from infra.db.session import get_session
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import URLRepository


@task(name="load-domain-urls")
def load_domain_urls_task(
    domain: str,
    limit: int,
) -> list[str]:
    logger = get_run_logger()

    if limit <= 0:
        logger.info("URL load skipped because limit=%d", limit)
        return []

    normalized_domain = _normalize_domain(domain)

    with get_session() as session:
        project = ProjectRepository.find_by_domain(
            session=session,
            domain=normalized_domain,
        )

        if project is not None:
            urls = URLRepository.find_by_project(
                session=session,
                project_id=cast(UUID, project.id),
                limit=limit,
            )

            result = [url_obj.url for url_obj in urls]

            logger.info(
                "Loaded %d URLs for project domain=%s",
                len(result),
                normalized_domain,
            )

            return result

        all_urls = URLRepository.find_all(session=session)

        result = [
            url_obj.url
            for url_obj in all_urls
            if _url_matches_domain(
                url=url_obj.url,
                domain=normalized_domain,
            )
        ][:limit]

        logger.info(
            "Loaded %d URLs by fallback domain matching for domain=%s",
            len(result),
            normalized_domain,
        )

        return result


def _normalize_domain(domain_or_url: str) -> str:
    value = domain_or_url.strip()

    parsed = urlparse(value)

    if parsed.netloc:
        return parsed.netloc.lower()

    value = value.removeprefix("https://")
    value = value.removeprefix("http://")
    value = value.strip("/")

    return value.lower()


def _url_matches_domain(
    url: str,
    domain: str,
) -> bool:
    parsed = urlparse(url)
    host = parsed.netloc.lower()

    if host == domain:
        return True

    if domain.startswith("www."):
        return host == domain.removeprefix("www.")

    return host == f"www.{domain}"