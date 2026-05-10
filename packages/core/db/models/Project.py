from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional
from uuid import UUID

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.Tenant import Tenant
    from packages.core.db.models.URL import URL


class ProjectStatus(str, enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"
    ARCHIVED = "archived"


class Project(BaseModel):
    """
    PROJECT ENTITY BELONGING TO A TENANT.

    One project represents one website/domain.
    """

    __tablename__ = "projects"

    __table_args__ = (
        UniqueConstraint(
            "tenant_id",
            "domain",
            name="uq_projects_tenant_id_domain",
        ),
    )

    tenant_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    domain: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    base_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    sitemap_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    website_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    keywords: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    data_sources: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    scan_interval_minutes: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )

    last_scan_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    status: Mapped[ProjectStatus] = mapped_column(
        SqlEnum(ProjectStatus, name="project_status_enum"),
        nullable=False,
        default=ProjectStatus.ACTIVE,
    )

    tenant: Mapped[Tenant] = relationship(
        "Tenant",
        back_populates="projects",
    )

    urls: Mapped[list[URL]] = relationship(
        "URL",
        back_populates="project",
        cascade="all, delete-orphan",
    )