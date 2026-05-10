from dataclasses import dataclass
from typing import Any
from uuid import UUID


@dataclass(frozen=True)
class GoogleMapsSourceConfig:
    project_id: UUID
    google_maps_url: str


@dataclass(frozen=True)
class GoogleMapsBusinessData:
    name: str | None
    address: str | None
    rating: float | None
    review_count: int | None
    website_url: str | None
    phone_number: str | None
    place_id: str | None
    raw_data: dict[str, Any]