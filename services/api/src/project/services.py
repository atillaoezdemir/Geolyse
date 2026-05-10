from uuid import UUID

from sqlalchemy.orm import Session

from packages.core.db.models.Project import Project
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from services.api.src.project.schemas import (
    ProjectCreateRequestDto,
    ProjectResponseDto,
)


class ProjectService:
    @staticmethod
    def get_all_projects(session: Session) -> list[ProjectResponseDto]:
        projects: list[Project] = ProjectRepository.find_all(session)
        return [ProjectResponseDto.from_entity(project) for project in projects]

    @staticmethod
    def get_project_by_id(
        session: Session,
        project_id: UUID,
    ) -> ProjectResponseDto | None:
        project: Project | None = ProjectRepository.find_by_id(session, project_id)

        if project is None:
            return None

        return ProjectResponseDto.from_entity(project)

    @staticmethod
    def get_projects_by_tenant(
        session: Session,
        tenant_id: UUID,
    ) -> list[ProjectResponseDto]:
        projects: list[Project] = ProjectRepository.find_all_by_tenant(
            session=session,
            tenant_id=tenant_id,
        )

        return [ProjectResponseDto.from_entity(project) for project in projects]

    @staticmethod
    def create_project(
        session: Session,
        request: ProjectCreateRequestDto,
    ) -> ProjectResponseDto:
        existing_project: Project | None = ProjectRepository.find_by_tenant_and_domain(
            session=session,
            tenant_id=request.tenant_id,
            domain=request.domain,
        )

        if existing_project is not None:
            raise ValueError("Project with this domain already exists for this tenant")

        project: Project = ProjectRepository.create(
            session=session,
            tenant_id=request.tenant_id,
            name=request.name,
            domain=request.domain,
            base_url=request.base_url,
            sitemap_url=request.sitemap_url,
            website_url=request.website_url,
            keywords=request.keywords,
            data_sources=request.data_sources,
            scan_interval_minutes=request.scan_interval_minutes,
        )

        return ProjectResponseDto.from_entity(project)