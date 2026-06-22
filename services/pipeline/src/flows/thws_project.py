from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from infra.db.session import get_session
from packages.core.db.models.Project import Project
from packages.core.db.repositories.ProjectRepository import ProjectRepository


THWS_PROJECT_NAME = "THWS"
THWS_DOMAIN = "www.thws.de"
THWS_BASE_URL = "https://www.thws.de"
THWS_WEBSITE_URL = "https://www.thws.de"
THWS_SITEMAP_URL: str | None = ""
THWS_SEED_URL = "https://www.thws.de"


def get_or_create_thws_project_id() -> UUID:
    with get_session() as session:
        project = get_or_create_thws_project(session=session)
        return project.id


def get_or_create_thws_project(session: Session) -> Project:
    existing_project = ProjectRepository.find_by_domain(
        session=session,
        domain=THWS_DOMAIN,
    )

    if existing_project is not None:
        return existing_project

    return ProjectRepository.get_or_create_by_domain(
        session=session,
        name=THWS_PROJECT_NAME,
        domain=THWS_DOMAIN,
        base_url=THWS_BASE_URL,
        sitemap_url=THWS_SITEMAP_URL,
        website_url=THWS_WEBSITE_URL,
    )