from uuid import UUID

from sqlalchemy.orm import Session

from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.repositories.URLRepository import URLRepository
from services.api.src.url.schemas import URLCreateRequestDto, URLResponseDto


class URLService:
    @staticmethod
    def get_urls_by_project(
        session: Session,
        project_id: UUID,
        limit: int | None = None,
    ) -> list[URLResponseDto]:
        urls: list[URL] = URLRepository.find_by_project(
            session=session,
            project_id=project_id,
            limit=limit,
        )

        return [URLResponseDto.from_entity(url_obj) for url_obj in urls]

    @staticmethod
    def get_pending_urls(
        session: Session,
        project_id: UUID,
        limit: int,
    ) -> list[URLResponseDto]:
        urls: list[URL] = URLRepository.find_pending_urls(
            session=session,
            project_id=project_id,
            limit=limit,
        )

        return [URLResponseDto.from_entity(url_obj) for url_obj in urls]

    @staticmethod
    def get_urls_by_status(
        session: Session,
        project_id: UUID,
        url_status: URLStatus,
        limit: int | None = None,
    ) -> list[URLResponseDto]:
        urls: list[URL] = URLRepository.find_by_status(
            session=session,
            project_id=project_id,
            status=url_status,
            limit=limit,
        )

        return [URLResponseDto.from_entity(url_obj) for url_obj in urls]

    @staticmethod
    def upsert_url(
        session: Session,
        request: URLCreateRequestDto,
    ) -> URLResponseDto:
        url_obj: URL = URLRepository.upsert(
            session=session,
            project_id=request.project_id,
            url=request.url,
            lastmod=request.lastmod,
        )

        return URLResponseDto.from_entity(url_obj)