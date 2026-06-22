import datetime
from typing import cast
from uuid import UUID, uuid4

from prefect import flow, task

from infra.db.session import get_session
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.google_maps.GoogleMapsSnapshot import GoogleMapsSnapshot
from packages.core.db.models.google_maps.ProjectGoogleMapsSource import ProjectGoogleMapsSource
from packages.core.db.repositories.ProjectGoogleMapsSourceRepository import ProjectGoogleMapsSourceRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.logging import get_logger
from crawler.google_maps_client import GoogleMapsClient
from flows.google_maps.data import GoogleMapsBusinessData, GoogleMapsSourceConfig

logger = get_logger(__name__)

class MockGoogleMapsClient:
    def fetch_business_data(
        self,
        google_maps_url: str,
    ) -> GoogleMapsBusinessData:
        return GoogleMapsBusinessData(
            name="Mock Google Maps Business",
            address="Mockstraße 1, 97070 Würzburg, Germany",
            rating=4.6,
            review_count=128,
            website_url="https://example.com",
            phone_number="+49 931 123456",
            place_id="ChIJMockPlaceId123456",
            raw_data={
                "provider": "mock",
                "source_url": google_maps_url,
                "google_maps_uri": google_maps_url,
            },
        )

@task(retries=2, retry_delay_seconds=30)
def fetch_google_maps_data(
    google_maps_url: str,
) -> GoogleMapsBusinessData:
    client = GoogleMapsClient()
    business_data = client.fetch_business_data(google_maps_url)

    logger.info(
        "Fetched Google Maps data for url=%s rating=%s review_count=%s",
        google_maps_url,
        business_data.rating,
        business_data.review_count,
    )

    return business_data


def extract_google_maps_config(project: Project) -> GoogleMapsSourceConfig | None:
    google_maps_config = _extract_google_maps_source_config(project.data_sources)

    if not google_maps_config:
        return None

    if google_maps_config.get("enabled") is not True:
        return None

    google_maps_url = google_maps_config.get("url")

    if not isinstance(google_maps_url, str) or not google_maps_url:
        return None

    return GoogleMapsSourceConfig(
        project_id=project.id,
        google_maps_url=google_maps_url,
    )


def _extract_google_maps_source_config(
    data_sources: object,
) -> dict[str, object] | None:
    if isinstance(data_sources, dict):
        nested_config = data_sources.get("google_maps")

        if isinstance(nested_config, dict):
            return cast(dict[str, object], nested_config)

        if data_sources.get("type") == "google_maps":
            return cast(dict[str, object], data_sources)

        return None

    if not isinstance(data_sources, list):
        return None

    for data_source in data_sources:
        if not isinstance(data_source, dict):
            continue

        if data_source.get("type") == "google_maps":
            return cast(dict[str, object], data_source)

        nested_config = data_source.get("google_maps")

        if isinstance(nested_config, dict):
            return cast(dict[str, object], nested_config)

    return None


@task
def load_google_maps_project_config(
    project_id: UUID,
) -> GoogleMapsSourceConfig:
    """
    Loads and validates Google Maps config for one project.
    """
    with get_session() as session:
        project = ProjectRepository.find_by_id(
            session=session,
            entity_id=project_id,
        )

        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        if project.status != ProjectStatus.ACTIVE:
            raise ValueError(
                f"Project {project_id} is not ACTIVE. Current status: {project.status}"
            )

        config = extract_google_maps_config(project)

        if config is None:
            raise ValueError(
                f"Project {project_id} does not have an enabled google_maps data source."
            )

        logger.info(
            "Loaded Google Maps config for project %s",
            project_id,
        )

        return config


@task
def ensure_google_maps_source(
    config: GoogleMapsSourceConfig,
) -> UUID:
    """
    Ensures that project_google_maps_sources contains the given source.

    Returns the source id.
    """
    with get_session() as session:
        source = ProjectGoogleMapsSourceRepository.find_by_project_id_and_url(
            session=session,
            project_id=config.project_id,
            google_maps_url=config.google_maps_url,
        )

        if source is not None:
            logger.info(
                "Google Maps source already exists: %s",
                source.id,
            )
            return source.id

        source = ProjectGoogleMapsSource(
            id=uuid4(),
            project_id=config.project_id,
            google_maps_url=config.google_maps_url,
            is_active=True,
        )

        session.add(source)

        logger.info(
            "Created Google Maps source %s for project %s",
            source.id,
            config.project_id,
        )

        return source.id


@task
def save_google_maps_snapshot(
    source_id: UUID,
    business_data: GoogleMapsBusinessData,
) -> UUID:
    """
    Saves fetched Google Maps data as a new snapshot.
    Also updates the source place_id if it was resolved by Google Places API.
    """
    with get_session() as session:
        source = ProjectGoogleMapsSourceRepository.find_by_id(
            session=session,
            entity_id=source_id,
        )

        if source is None:
            raise ValueError(f"Google Maps source not found: {source_id}")

        if business_data.place_id and source.place_id != business_data.place_id:
            source.place_id = business_data.place_id

        snapshot = GoogleMapsSnapshot(
            id=uuid4(),
            source_id=source_id,
            name=business_data.name,
            address=business_data.address,
            rating=business_data.rating,
            review_count=business_data.review_count,
            website_url=business_data.website_url,
            phone_number=business_data.phone_number,
            raw_data=business_data.raw_data,
            scraped_at=datetime.datetime.now(datetime.UTC),
        )

        session.add(snapshot)

        logger.info(
            "Created Google Maps snapshot %s for source %s",
            snapshot.id,
            source_id,
        )

        return snapshot.id


@flow(name="google-maps-project-snapshot-flow")
def google_maps_project_snapshot_flow(
    project_id: UUID,
) -> UUID:
    """
    Runs Google Maps snapshot pipeline for exactly one project.
    """
    config = load_google_maps_project_config(project_id)
    source_id = ensure_google_maps_source(config)
    business_data = fetch_google_maps_data(config.google_maps_url)
    snapshot_id = save_google_maps_snapshot(source_id, business_data)

    logger.info(
        "Google Maps project snapshot flow finished. project_id=%s snapshot_id=%s",
        project_id,
        snapshot_id,
    )

    return snapshot_id


if __name__ == "__main__":
    google_maps_project_snapshot_flow(
        project_id=UUID("00000000-0000-0000-0000-000000000000"),
    )
