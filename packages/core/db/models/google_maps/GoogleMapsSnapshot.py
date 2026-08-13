from datetime import datetime

from sqlalchemy import ForeignKey, String, Text, Numeric, Integer, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import mapped_column, MappedColumn

from packages.core.db.models.Base import BaseModel


class GoogleMapsSnapshot(BaseModel):
    __tablename__ = "google_maps_snapshots"

    source_id = mapped_column(
        ForeignKey("project_google_maps_sources.id", ondelete="CASCADE"), nullable=False
    )

    name: MappedColumn[str] = mapped_column(String, nullable=True)
    address: MappedColumn[str] = mapped_column(Text, nullable=True)
    rating: MappedColumn[float] = mapped_column(Numeric(2, 1), nullable=True)
    review_count: MappedColumn[int] = mapped_column(Integer, nullable=True)
    website_url: MappedColumn[str] = mapped_column(Text, nullable=True)
    phone_number: MappedColumn[str] = mapped_column(String, nullable=True)

    raw_data: MappedColumn[dict] = mapped_column(JSONB, nullable=True)
    scraped_at: MappedColumn[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
