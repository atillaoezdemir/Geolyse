from uuid import UUID

from prefect import flow

from infra.db.session import get_session
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import URLRepository
from sitemap.service import SitemapService


@flow(name="sitemap-flow")
def sitemap_flow(project_id: UUID) -> None:
    with get_session() as session:
        project = ProjectRepository.find_by_id(
            session=session,
            entity_id=project_id,
        )

        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        service = SitemapService()
        entries = service.fetch_all(project.sitemap_url)

        for entry in entries:
            URLRepository.upsert(
                session=session,
                project_id=project.id,
                url=entry["url"],
                lastmod=entry.get("lastmod"),
            )