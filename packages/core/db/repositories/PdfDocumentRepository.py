from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy import Select, and_, case, func, or_, select
from sqlalchemy.orm import Session

from packages.core.crawl_priority import normalize_url_for_crawl
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.repositories.BaseRepository import BaseRepository


class PdfDocumentRepository(BaseRepository[PdfDocument]):
    @staticmethod
    def find_by_id(session: Session, entity_id: UUID) -> PdfDocument | None:
        stmt: Select[tuple[PdfDocument]] = select(PdfDocument).where(PdfDocument.id == entity_id)
        return session.scalar(stmt)

    @staticmethod
    def find_by_project_and_pdf_url(
        session: Session,
        project_id: UUID,
        pdf_url: str,
    ) -> PdfDocument | None:
        normalized_pdf_url = _normalize_pdf_url_for_storage(pdf_url)
        return session.scalar(
            select(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.pdf_url == normalized_pdf_url)
            .limit(1)
        )

    @staticmethod
    def upsert_discovered(
        session: Session,
        *,
        project_id: UUID,
        source_page_id: UUID,
        pdf_url: str,
        anchor_text: str | None,
        is_within_project_limit: bool = True,
        seen_at: datetime | None = None,
    ) -> PdfDocument:
        now = seen_at or _now()
        normalized_pdf_url = _normalize_pdf_url_for_storage(pdf_url)
        pdf_document = PdfDocumentRepository.find_by_project_and_pdf_url(
            session=session,
            project_id=project_id,
            pdf_url=normalized_pdf_url,
        )
        if pdf_document is None:
            pdf_document = PdfDocument(
                id=uuid4(),
                project_id=project_id,
                pdf_url=normalized_pdf_url,
                status=PdfDocumentStatus.PENDING,
                retry_count=0,
                is_within_project_limit=is_within_project_limit,
            )
            session.add(pdf_document)
        elif is_within_project_limit:
            pdf_document.is_within_project_limit = True

        source = session.scalar(
            select(PdfDocumentSource)
            .where(PdfDocumentSource.pdf_document_id == pdf_document.id)
            .where(PdfDocumentSource.source_page_id == source_page_id)
            .limit(1)
        )
        if source is None:
            session.add(
                PdfDocumentSource(
                    id=uuid4(),
                    pdf_document_id=pdf_document.id,
                    source_page_id=source_page_id,
                    anchor_text=anchor_text.strip() if anchor_text else None,
                    first_seen_at=now,
                    last_seen_at=now,
                )
            )
        else:
            source.anchor_text = anchor_text.strip() if anchor_text else None
            source.last_seen_at = now

        # SessionLocal intentionally has autoflush disabled. Flush here so another
        # discovery of the same PDF in this run sees the canonical document/source
        # instead of creating duplicates.
        session.flush()
        return pdf_document

    @staticmethod
    def count_within_project_limit(session: Session, *, project_id: UUID) -> int:
        return int(
            session.scalar(
                select(func.count(PdfDocument.id))
                .where(PdfDocument.project_id == project_id)
                .where(PdfDocument.is_within_project_limit.is_(True))
            )
            or 0
        )

    @staticmethod
    def enforce_project_limit(session: Session, *, project_id: UUID, max_pdfs: int) -> None:
        """Keep a stable, project-wide active set without deleting PDF history."""
        documents = list(
            session.scalars(
                select(PdfDocument)
                .where(PdfDocument.project_id == project_id)
                .order_by(PdfDocument.created_at.asc(), PdfDocument.id.asc())
            ).all()
        )
        for index, document in enumerate(documents):
            document.is_within_project_limit = index < max_pdfs
        session.flush()

    @staticmethod
    def claim_next_pending_batch(
        session: Session,
        *,
        project_id: UUID,
        batch_size: int,
        stale_after: timedelta = timedelta(minutes=30),
        now: datetime | None = None,
    ) -> list[PdfDocument]:
        if batch_size <= 0:
            return []
        claimed_at = now or _now()
        stmt: Select[tuple[PdfDocument]] = (
            select(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(
                or_(
                    and_(
                        PdfDocument.status == PdfDocumentStatus.PENDING,
                        or_(
                            PdfDocument.next_retry_at.is_(None),
                            PdfDocument.next_retry_at <= claimed_at,
                        ),
                    ),
                    (PdfDocument.status == PdfDocumentStatus.PROCESSING)
                    & (PdfDocument.processing_started_at < claimed_at - stale_after),
                )
            )
            .order_by(
                case(
                    (PdfDocument.status == PdfDocumentStatus.PENDING, 0), else_=1,
                ),
                PdfDocument.last_checked_at.asc().nullsfirst(),
                PdfDocument.created_at.asc(),
            )
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        )
        documents = list(session.scalars(stmt).all())
        for pdf_document in documents:
            PdfDocumentRepository.mark_processing(pdf_document, claimed_at=claimed_at)
        session.flush()
        return documents

    @staticmethod
    def claim_next_ocr_batch(
        session: Session,
        *,
        project_id: UUID,
        batch_size: int,
        stale_after: timedelta = timedelta(minutes=30),
        now: datetime | None = None,
    ) -> list[PdfDocument]:
        if batch_size <= 0:
            return []
        claimed_at = now or _now()
        stmt: Select[tuple[PdfDocument]] = (
            select(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(
                or_(
                    and_(
                        PdfDocument.status == PdfDocumentStatus.OCR_PENDING,
                        or_(
                            PdfDocument.next_retry_at.is_(None),
                            PdfDocument.next_retry_at <= claimed_at,
                        ),
                    ),
                    (PdfDocument.status == PdfDocumentStatus.OCR_PROCESSING)
                    & (PdfDocument.processing_started_at < claimed_at - stale_after),
                )
            )
            .order_by(PdfDocument.created_at.asc())
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        )
        documents = list(session.scalars(stmt).all())
        for pdf_document in documents:
            PdfDocumentRepository.mark_ocr_processing(pdf_document, claimed_at=claimed_at)
        session.flush()
        return documents

    @staticmethod
    def mark_processing(pdf_document: PdfDocument, claimed_at: datetime | None = None) -> None:
        now = claimed_at or _now()
        pdf_document.status = PdfDocumentStatus.PROCESSING
        pdf_document.error = None
        pdf_document.processing_started_at = now
        pdf_document.next_retry_at = None
        pdf_document.updated_at = now

    @staticmethod
    def mark_parsed(pdf_document: PdfDocument, needs_ocr: bool, checked_at: datetime) -> None:
        pdf_document.status = (
            PdfDocumentStatus.OCR_PENDING if needs_ocr else PdfDocumentStatus.PARSED
        )
        pdf_document.error = None
        pdf_document.last_checked_at = checked_at
        pdf_document.processing_started_at = None
        pdf_document.next_retry_at = None
        pdf_document.updated_at = checked_at

    @staticmethod
    def mark_ocr_processing(pdf_document: PdfDocument, claimed_at: datetime | None = None) -> None:
        now = claimed_at or _now()
        pdf_document.status = PdfDocumentStatus.OCR_PROCESSING
        pdf_document.error = None
        pdf_document.processing_started_at = now
        pdf_document.next_retry_at = None
        pdf_document.updated_at = now

    @staticmethod
    def mark_ocr_completed(pdf_document: PdfDocument, checked_at: datetime) -> None:
        pdf_document.status = PdfDocumentStatus.PARSED
        pdf_document.error = None
        pdf_document.last_checked_at = checked_at
        pdf_document.processing_started_at = None
        pdf_document.next_retry_at = None
        pdf_document.updated_at = checked_at

    @staticmethod
    def mark_download_retry_pending(
        pdf_document: PdfDocument,
        error: str,
        next_retry_at: datetime,
    ) -> None:
        pdf_document.status = PdfDocumentStatus.PENDING
        pdf_document.error = error
        pdf_document.retry_count = (pdf_document.retry_count or 0) + 1
        pdf_document.next_retry_at = next_retry_at
        pdf_document.processing_started_at = None
        pdf_document.updated_at = _now()

    @staticmethod
    def mark_ocr_retry_pending(
        pdf_document: PdfDocument,
        error: str,
        next_retry_at: datetime,
    ) -> None:
        pdf_document.status = PdfDocumentStatus.OCR_PENDING
        pdf_document.error = error
        pdf_document.retry_count = (pdf_document.retry_count or 0) + 1
        pdf_document.next_retry_at = next_retry_at
        pdf_document.processing_started_at = None
        pdf_document.updated_at = _now()

    @staticmethod
    def mark_failed(pdf_document: PdfDocument, error: str, checked_at: datetime) -> None:
        pdf_document.status = PdfDocumentStatus.FAILED
        pdf_document.error = error
        pdf_document.last_checked_at = checked_at
        pdf_document.processing_started_at = None
        pdf_document.next_retry_at = None
        pdf_document.updated_at = checked_at


def _normalize_pdf_url_for_storage(pdf_url: str) -> str:
    normalized_url = normalize_url_for_crawl(pdf_url, preserve_query=True)
    return normalized_url or ""


def _now() -> datetime:
    return datetime.now(timezone.utc)
