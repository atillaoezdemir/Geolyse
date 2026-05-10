from typing import List, Optional
from uuid import UUID

from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from packages.core.db.models.google_maps.GoogleMapsSnapshot import GoogleMapsSnapshot
from packages.core.db.repositories.BaseRepository import BaseRepository


class GoogleMapsSnapshotRepository(BaseRepository[GoogleMapsSnapshot]):
    """
    GOOGLE MAPS SNAPSHOT-SPECIFIC REPOSITORY EXTENDING BASE CRUD OPERATIONS.

    This repository contains data-access queries for scraped Google Maps snapshots.

    Responsibilities:
    - Find snapshots by source
    - Retrieve the latest snapshot for a source
    - Query historical scrape results
    - Check whether a source already has snapshots
    """

    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> Optional[GoogleMapsSnapshot]:
        stmt: Select[tuple[GoogleMapsSnapshot]] = (
            select(GoogleMapsSnapshot)
            .where(GoogleMapsSnapshot.id == entity_id)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> List[GoogleMapsSnapshot]:
        stmt: Select[tuple[GoogleMapsSnapshot]] = select(GoogleMapsSnapshot)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_source_id(
        session: Session,
        source_id: UUID,
    ) -> List[GoogleMapsSnapshot]:
        stmt: Select[tuple[GoogleMapsSnapshot]] = (
            select(GoogleMapsSnapshot)
            .where(GoogleMapsSnapshot.source_id == source_id)
            .order_by(desc(GoogleMapsSnapshot.scraped_at))
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_latest_by_source_id(
        session: Session,
        source_id: UUID,
    ) -> Optional[GoogleMapsSnapshot]:
        stmt: Select[tuple[GoogleMapsSnapshot]] = (
            select(GoogleMapsSnapshot)
            .where(GoogleMapsSnapshot.source_id == source_id)
            .order_by(desc(GoogleMapsSnapshot.scraped_at))
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_latest_snapshots_by_source_ids(
        session: Session,
        source_ids: List[UUID],
    ) -> List[GoogleMapsSnapshot]:
        """
        Returns snapshots for the given sources ordered by newest first.

        Note:
        This does not return only one snapshot per source. It returns all snapshots
        for the given source IDs, ordered by scraped_at descending.
        """
        if not source_ids:
            return []

        stmt: Select[tuple[GoogleMapsSnapshot]] = (
            select(GoogleMapsSnapshot)
            .where(GoogleMapsSnapshot.source_id.in_(source_ids))
            .order_by(
                GoogleMapsSnapshot.source_id,
                desc(GoogleMapsSnapshot.scraped_at),
            )
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_snapshots_after(
        session: Session,
        source_id: UUID,
        scraped_after,
    ) -> List[GoogleMapsSnapshot]:
        """
        Returns snapshots for a source after the given timestamp.

        scraped_after should match the type of GoogleMapsSnapshot.scraped_at.
        Usually this is datetime.
        """
        stmt: Select[tuple[GoogleMapsSnapshot]] = (
            select(GoogleMapsSnapshot)
            .where(
                GoogleMapsSnapshot.source_id == source_id,
                GoogleMapsSnapshot.scraped_at >= scraped_after,
            )
            .order_by(desc(GoogleMapsSnapshot.scraped_at))
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def exists_by_source_id(
        session: Session,
        source_id: UUID,
    ) -> bool:
        stmt: Select[tuple[UUID]] = (
            select(GoogleMapsSnapshot.id)
            .where(GoogleMapsSnapshot.source_id == source_id)
            .limit(1)
        )
        return session.scalar(stmt) is not None

    @staticmethod
    def find_latest_snapshot_per_source(
            session: Session,
            source_ids: List[UUID],
    ) -> List[GoogleMapsSnapshot]:
        if not source_ids:
            return []

        stmt: Select[tuple[GoogleMapsSnapshot]] = (
            select(GoogleMapsSnapshot)
            .where(GoogleMapsSnapshot.source_id.in_(source_ids))
            .distinct(GoogleMapsSnapshot.source_id)
            .order_by(
                GoogleMapsSnapshot.source_id,
                desc(GoogleMapsSnapshot.scraped_at),
            )
        )

        return list(session.scalars(stmt).all())