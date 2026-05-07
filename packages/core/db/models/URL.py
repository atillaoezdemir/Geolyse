from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import String, Text, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID as PGUUID
import uuid

from packages.core.db.models.Base import BaseModel


class URL(BaseModel):
    __tablename__ = "urls"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)

    status: Mapped[str] = mapped_column(String, default="pending")  # pending, processing, done, failed

    lastmod: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    last_crawled: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now())