from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SqlEnum,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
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
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
        default=list,
    )

    data_sources: Mapped[list[dict[str, object]]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
        default=list,
    )

    allowed_hosts: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    include_path_prefixes: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    exclude_path_prefixes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    max_urls: Mapped[int] = mapped_column(Integer, nullable=False, default=200)
    max_depth: Mapped[int] = mapped_column(Integer, nullable=False, default=4)
    max_pdfs: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    max_pdfs_per_page: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    worker_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=20)
    ai_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=20)
    respect_robots_txt: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    request_timeout: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    concurrency_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=5)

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
