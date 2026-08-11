from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.crawl_priority import normalize_url_for_crawl
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.repositories.BaseRepository import BaseRepository


class PdfDocumentRepository(BaseRepository[PdfDocument]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> PdfDocument | None:
        stmt: Select[tuple[PdfDocument]] = select(PdfDocument).where(
            PdfDocument.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> list[PdfDocument]:
        stmt: Select[tuple[PdfDocument]] = select(PdfDocument)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_project_and_pdf_url(
        session: Session,
        project_id: UUID,
        pdf_url: str,
    ) -> PdfDocument | None:
        normalized_pdf_url = _normalize_pdf_url_for_storage(pdf_url)
        stmt: Select[tuple[PdfDocument]] = (
            select(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.pdf_url == normalized_pdf_url)
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def upsert_discovered(
        session: Session,
        project_id: UUID,
        source_page_id: UUID | None,
        source_page_url: str,
        pdf_url: str,
        anchor_text: str | None,
    ) -> PdfDocument:
        normalized_pdf_url = _normalize_pdf_url_for_storage(pdf_url)
        existing_document = PdfDocumentRepository.find_by_project_and_pdf_url(
            session=session,
            project_id=project_id,
            pdf_url=normalized_pdf_url,
        )

        if existing_document is not None:
            existing_document.source_page_id = source_page_id
            existing_document.source_page_url = source_page_url
            existing_document.anchor_text = anchor_text
            return existing_document

        pdf_document = PdfDocument(
            id=uuid4(),
            project_id=project_id,
            source_page_id=source_page_id,
            source_page_url=source_page_url,
            pdf_url=normalized_pdf_url,
            anchor_text=anchor_text,
        )

        session.add(pdf_document)

        return pdf_document

    @staticmethod
    def store_success(
        pdf_document: PdfDocument,
        file_name: str,
        status_code: int | None,
        content_type: str | None,
        content_length: int,
        content_hash: str,
        title: str | None,
        extracted_text: str,
        first_500_words: str,
        fetched_at: datetime,
    ) -> None:
        content_changed = pdf_document.content_hash != content_hash

        pdf_document.file_name = file_name
        pdf_document.status_code = status_code
        pdf_document.content_type = content_type
        pdf_document.content_length = content_length
        pdf_document.content_hash = content_hash
        pdf_document.error = None
        pdf_document.fetched_at = fetched_at

        if content_changed:
            pdf_document.title = title
            pdf_document.extracted_text = extracted_text
            pdf_document.first_500_words = first_500_words

    @staticmethod
    def store_failure(
        pdf_document: PdfDocument,
        status_code: int | None,
        content_type: str | None,
        content_length: int | None,
        file_name: str | None,
        error: str,
        fetched_at: datetime,
    ) -> None:
        pdf_document.status_code = status_code
        pdf_document.content_type = content_type
        pdf_document.content_length = content_length
        pdf_document.file_name = file_name
        pdf_document.error = error
        pdf_document.fetched_at = fetched_at


def is_successfully_parsed_pdf_document(
    pdf_document: PdfDocument,
) -> bool:
    has_text = bool(
        (pdf_document.extracted_text and pdf_document.extracted_text.strip())
        or (pdf_document.first_500_words and pdf_document.first_500_words.strip())
    )

    return pdf_document.error is None and bool(pdf_document.content_hash) and has_text


def _normalize_pdf_url_for_storage(
    pdf_url: str,
) -> str:
    normalized_url = normalize_url_for_crawl(pdf_url, preserve_query=True)

    if normalized_url is None:
        return ""

    return normalized_url
