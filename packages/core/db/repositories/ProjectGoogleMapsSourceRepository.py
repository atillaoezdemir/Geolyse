from typing import List, Optional
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.google_maps.ProjectGoogleMapsSource import ProjectGoogleMapsSource
from packages.core.db.repositories.BaseRepository import BaseRepository


class ProjectGoogleMapsSourceRepository(BaseRepository[ProjectGoogleMapsSource]):
    """
    PROJECT GOOGLE MAPS SOURCE-SPECIFIC REPOSITORY EXTENDING BASE CRUD OPERATIONS.

    This repository contains data-access queries for Google Maps sources that belong
    to projects.

    Responsibilities:
    - Find Google Maps sources by project
    - Find active sources for pipeline execution
    - Lookup sources by URL or place_id
    - Check whether a source already exists
    """

    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> Optional[ProjectGoogleMapsSource]:
        stmt: Select[tuple[ProjectGoogleMapsSource]] = (
            select(ProjectGoogleMapsSource)
            .where(ProjectGoogleMapsSource.id == entity_id)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> List[ProjectGoogleMapsSource]:
        stmt: Select[tuple[ProjectGoogleMapsSource]] = select(ProjectGoogleMapsSource)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_project_id(
        session: Session,
        project_id: UUID,
    ) -> List[ProjectGoogleMapsSource]:
        stmt: Select[tuple[ProjectGoogleMapsSource]] = (
            select(ProjectGoogleMapsSource)
            .where(ProjectGoogleMapsSource.project_id == project_id)
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_active_by_project_id(
        session: Session,
        project_id: UUID,
    ) -> List[ProjectGoogleMapsSource]:
        stmt: Select[tuple[ProjectGoogleMapsSource]] = (
            select(ProjectGoogleMapsSource)
            .where(
                ProjectGoogleMapsSource.project_id == project_id,
                ProjectGoogleMapsSource.is_active.is_(True),
            )
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_active_sources(
        session: Session,
    ) -> List[ProjectGoogleMapsSource]:
        """
        Returns all active Google Maps sources.

        This is useful for Prefect pipeline runs where every active source
        should be scraped.
        """
        stmt: Select[tuple[ProjectGoogleMapsSource]] = (
            select(ProjectGoogleMapsSource)
            .where(ProjectGoogleMapsSource.is_active.is_(True))
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_project_id_and_url(
        session: Session,
        project_id: UUID,
        google_maps_url: str,
    ) -> Optional[ProjectGoogleMapsSource]:
        stmt: Select[tuple[ProjectGoogleMapsSource]] = (
            select(ProjectGoogleMapsSource)
            .where(
                ProjectGoogleMapsSource.project_id == project_id,
                ProjectGoogleMapsSource.google_maps_url == google_maps_url,
            )
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_place_id(
        session: Session,
        place_id: str,
    ) -> Optional[ProjectGoogleMapsSource]:
        stmt: Select[tuple[ProjectGoogleMapsSource]] = (
            select(ProjectGoogleMapsSource)
            .where(ProjectGoogleMapsSource.place_id == place_id)
        )
        return session.scalar(stmt)

    @staticmethod
    def exists_by_project_id_and_url(
        session: Session,
        project_id: UUID,
        google_maps_url: str,
    ) -> bool:
        stmt: Select[tuple[UUID]] = (
            select(ProjectGoogleMapsSource.id)
            .where(
                ProjectGoogleMapsSource.project_id == project_id,
                ProjectGoogleMapsSource.google_maps_url == google_maps_url,
            )
        )
        return session.scalar(stmt) is not None

    @staticmethod
    def exists_by_place_id(
        session: Session,
        place_id: str,
    ) -> bool:
        stmt: Select[tuple[UUID]] = (
            select(ProjectGoogleMapsSource.id)
            .where(ProjectGoogleMapsSource.place_id == place_id)
        )
        return session.scalar(stmt) is not None