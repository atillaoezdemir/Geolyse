from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, Select
from sqlalchemy.orm import Session

from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.repositories.BaseRepository import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """
    PROJECT-SPECIFIC REPOSITORY EXTENDING BASE CRUD OPERATIONS.

    This repository contains domain-specific queries for the Project entity.
    It should only include data-access logic (no business logic).

    Responsibilities:
    - Filter by status
    - Lookup by unique fields (email)
    - Query operational subsets (e.g., active projects for scanning)
    """
    @staticmethod
    def find_by_id(session: Session, entity_id: UUID) -> Optional[Project]:
        stmt: Select[tuple[Project]] = select(Project).where(Project.id == entity_id)
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> List[Project]:
        stmt: Select[tuple[Project]] = select(Project)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_active_projects(session: Session) -> List[Project]:
        # Returns all projects currently marked as ACTIVE
        stmt: Select[tuple[Project]] = select(Project).where(Project.status == ProjectStatus.ACTIVE)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_email(session: Session, email: str) -> Optional[Project]:
        # Lookup project by unique email
        stmt = select(Project).where(Project.email == email)
        return session.scalar(stmt)

    @staticmethod
    def find_by_status(session: Session, status: ProjectStatus) -> List[Project]:
        # Generic status-based filter (more flexible than only ACTIVE)
        stmt = select(Project).where(Project.status == status)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_projects_due_for_scan(session: Session, current_time: int) -> List[Project]:
        """
        Returns projects that should be scanned based on:
        - ACTIVE status
        - scan_interval_minutes
        - last_scan_at
        """
        stmt: Select[tuple[Project]] = select(Project).where(
            Project.status == ProjectStatus.ACTIVE,
            Project.scan_interval_minutes.is_not(None),
            (
                Project.last_scan_at.is_(None)
                |
                (Project.last_scan_at + Project.scan_interval_minutes * 60 <= current_time)
            )
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def exists_by_email(session: Session, email: str) -> bool:
        # Efficient existence check (used for validation)
        stmt: Select[tuple[UUID]] = select(Project.id).where(Project.email == email)
        return session.scalar(stmt) is not None