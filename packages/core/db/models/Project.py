from __future__ import annotations

import enum
from datetime import datetime
from typing import List, Optional

from sqlalchemy import String, Text, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import Enum as SqlEnum

from packages.core.db.models.Base import BaseModel


class ProjectStatus(str, enum.Enum):
    """
    ENUM DEFINING THE LIFECYCLE STATE OF A PROJECT.

    Stored as a PostgreSQL ENUM type via SQLAlchemy.
    Using `str` inheritance ensures compatibility with JSON serialization
    and frameworks like FastAPI.
    """

    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"

class Project(BaseModel):
    """
    CORE DOMAIN ENTITY REPRESENTING A GEO-ANALYSIS PROJECT.

    This model encapsulates:
    - authentication-related data (email, password_hash)
    - crawling configuration (keywords, data sources, scan interval)
    - runtime metadata (last_scan_at, status)

    Design considerations:
    - JSONB is used for flexible, schema-less data (keywords, data_sources)
    - status is strongly typed via ENUM for consistency
    - audit fields are inherited from BaseModel
    """
    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    email: Mapped[Optional[str]] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # Target website for crawling / analysis
    website_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    # List of keywords used for geo-analysis / search queries
    keywords: Mapped[List[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )
    # External data sources (e.g., Google Maps, APIs)
    # Flexible schema → list of dicts
    data_sources: Mapped[List[dict]] = mapped_column(JSONB, default=list)

    # Frequency of scanning job (in minutes)
    scan_interval_minutes: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )

    # Timestamp of last successful scan execution
    last_scan_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    # Current lifecycle state of the project
    status: Mapped[ProjectStatus] = mapped_column(
        SqlEnum(ProjectStatus, name="project_status_enum"),
        nullable=False,
        default=ProjectStatus.ACTIVE
    )