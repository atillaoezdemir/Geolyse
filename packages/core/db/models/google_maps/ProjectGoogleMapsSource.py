from uuid import UUID

from sqlalchemy import ForeignKey, Text, String, Boolean, UniqueConstraint
from sqlalchemy.orm import mapped_column, MappedColumn

from packages.core.db.models.Base import BaseModel


class ProjectGoogleMapsSource(BaseModel):
    __tablename__ = "project_google_maps_sources"

    project_id: MappedColumn[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )

    google_maps_url: MappedColumn[str] = mapped_column(Text, nullable=False)
    place_id: MappedColumn[str] = mapped_column(String, nullable=True)
    is_active: MappedColumn[bool] = mapped_column(Boolean, default=True, nullable=False)

    __table_args__ = (
        UniqueConstraint("project_id", "google_maps_url"),
    )
