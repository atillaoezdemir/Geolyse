from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class URL(BaseModel):
    __tablename__ = "urls"

    url: Mapped[str] = mapped_column(
        Text,
        unique=True,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String,
        default="pending",
        nullable=False,
    )

    lastmod: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    last_crawled: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    retry_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    error: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )