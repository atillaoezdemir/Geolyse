from __future__ import annotations

from uuid import uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

import packages.core.db.models  # noqa: F401
from packages.core.db.models.Base import Base
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.repositories.PdfDocumentRepository import PdfDocumentRepository


def test_pdf_document_upsert_deduplicates_per_project() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with session_factory() as session:
        project = Project(
            id=uuid4(),
            name="THWS",
            domain="www.thws.de",
            base_url="https://www.thws.de",
            website_url="https://www.thws.de",
            sitemap_url="",
            status=ProjectStatus.ACTIVE,
            keywords=[],
            data_sources=[],
        )
        source_page = URL(
            id=uuid4(),
            project_id=project.id,
            url="https://www.thws.de/studium/",
            status=URLStatus.DONE,
        )
        session.add(project)
        session.add(source_page)
        session.commit()

        first_document = PdfDocumentRepository.upsert_discovered(
            session=session,
            project_id=project.id,
            source_page_id=source_page.id,
            pdf_url="https://www.thws.de/docs/module.pdf",
            anchor_text="Module handbook",
        )
        session.commit()

        second_document = PdfDocumentRepository.upsert_discovered(
            session=session,
            project_id=project.id,
            source_page_id=source_page.id,
            pdf_url="https://www.thws.de/docs/module.pdf",
            anchor_text="Updated anchor",
        )
        session.commit()

        documents = list(session.scalars(select(PdfDocument)).all())

    assert len(documents) == 1
    assert first_document.id == second_document.id
    source = session.scalar(select(PdfDocumentSource).where(PdfDocumentSource.pdf_document_id == documents[0].id))
    assert source is not None
    assert source.anchor_text == "Updated anchor"


def test_pdf_document_upsert_normalizes_fragments_before_deduplication() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with session_factory() as session:
        project = Project(
            id=uuid4(),
            name="THWS",
            domain="www.thws.de",
            base_url="https://www.thws.de",
            website_url="https://www.thws.de",
            sitemap_url="",
            status=ProjectStatus.ACTIVE,
            keywords=[],
            data_sources=[],
        )
        source_page = URL(
            id=uuid4(),
            project_id=project.id,
            url="https://www.thws.de/studieninteressierte/",
            status=URLStatus.DONE,
        )
        session.add(project)
        session.add(source_page)
        session.commit()

        first_document = PdfDocumentRepository.upsert_discovered(
            session=session,
            project_id=project.id,
            source_page_id=source_page.id,
            pdf_url="http://www.thws.de/docs/module.pdf#page=2",
            anchor_text="Module handbook",
        )
        second_document = PdfDocumentRepository.upsert_discovered(
            session=session,
            project_id=project.id,
            source_page_id=source_page.id,
            pdf_url="https://www.thws.de/docs/module.pdf",
            anchor_text="Updated anchor",
        )
        session.commit()

        documents = list(session.scalars(select(PdfDocument)).all())

    assert len(documents) == 2
    assert first_document.id != second_document.id
    assert {document.pdf_url for document in documents} == {
        "http://www.thws.de/docs/module.pdf",
        "https://www.thws.de/docs/module.pdf",
    }
