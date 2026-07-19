import logging
from typing import List, Optional
from uuid import UUID

from infra.db.session import get_session
from packages.core.db.models.Project import Project
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from services.api.src.project.schemas import ProjectResponseDto, ProjectUrlFiltersUpdateDto

logger = logging.getLogger(__name__)

def get_all_projects() -> List[ProjectResponseDto]:
    with get_session() as session:
        project_list: List[Project] = ProjectRepository.find_all(session)
    project_dto_list: List[ProjectResponseDto] = ProjectResponseDto.to_dto_list(project_list)
    return project_dto_list

def get_project_by_id(project_id: str)-> Optional[ProjectResponseDto]:
    with get_session() as session:
        project: Project | None = ProjectRepository.find_by_id(session, UUID(project_id))
    project_dto: Optional[ProjectResponseDto] = None
    if project:
        project_dto = ProjectResponseDto.to_dto(project)
    return project_dto


def update_project_url_filters(
    project_id: str,
    payload: ProjectUrlFiltersUpdateDto,
) -> Optional[ProjectResponseDto]:
    with get_session() as session:
        project = ProjectRepository.update_url_prefix_filters(
            session=session,
            project_id=UUID(project_id),
            include_url_prefixes=payload.include_url_prefixes,
            exclude_url_prefixes=payload.exclude_url_prefixes,
        )

    if project is None:
        return None

    return ProjectResponseDto.to_dto(project)
