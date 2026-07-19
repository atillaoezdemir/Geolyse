from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SqlEnum, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.URL import URL


class ProjectStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class Project(BaseModel):
    __tablename__ = "projects"

    __table_args__ = (
        UniqueConstraint(
            "domain",
            name="uq_projects_domain",
        ),
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    domain: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    base_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    website_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    sitemap_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="",
    )

    status: Mapped[ProjectStatus] = mapped_column(
        SqlEnum(
            ProjectStatus,
            name="project_status_enum",
            native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=ProjectStatus.ACTIVE,
    )

    keywords: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    data_sources: Mapped[list[dict[str, object]]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    include_url_prefixes: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    exclude_url_prefixes: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    scan_interval_minutes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    last_scan_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    urls: Mapped[list[URL]] = relationship(
        "URL",
        back_populates="project",
        cascade="all, delete-orphan",
    )
