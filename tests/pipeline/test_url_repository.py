from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from packages.core.db.models.Base import Base
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import URLRepository


def test_url_upsert_force_pending_refreshes_existing_url_without_duplicate() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with session_factory() as session:
        project = ProjectRepository.create(
            session=session,
            name="FIW",
            domain="fiw.thws.de",
            base_url="https://fiw.thws.de/fakultaet",
            website_url="https://fiw.thws.de/fakultaet",
        )
        first = URLRepository.upsert(
            session=session,
            project_id=project.id,
            url="https://fiw.thws.de/fakultaet/",
        )
        first.status = URLStatus.DONE
        first.error = "old error"
        session.commit()

        refreshed = URLRepository.upsert(
            session=session,
            project_id=project.id,
            url="https://fiw.thws.de/fakultaet/",
            force_pending=True,
        )
        session.commit()

        urls = list(session.scalars(select(URL).where(URL.project_id == project.id)).all())

    assert refreshed.id == first.id
    assert refreshed.status == URLStatus.PENDING
    assert refreshed.error is None
    assert len(urls) == 1


def test_url_upsert_deduplicates_repeated_url_in_same_session() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with session_factory() as session:
        project = ProjectRepository.create(
            session=session,
            name="Bamberg",
            domain="www.uni-bamberg.de",
            base_url="https://www.uni-bamberg.de",
            website_url="https://www.uni-bamberg.de",
        )
        first = URLRepository.upsert(
            session=session,
            project_id=project.id,
            url="https://www.uni-bamberg.de",
        )
        second = URLRepository.upsert(
            session=session,
            project_id=project.id,
            url="https://www.uni-bamberg.de",
        )
        session.commit()

        urls = list(session.scalars(select(URL).where(URL.project_id == project.id)).all())

    assert second.id == first.id
    assert len(urls) == 1
