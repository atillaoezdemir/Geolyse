from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.Project import Project


class Tenant(BaseModel):
    """
    TENANT ENTITY.

    A tenant represents one customer/business account.
    Each tenant can own multiple projects/websites.
    """

    __tablename__ = "tenants"

    __table_args__ = (
        UniqueConstraint(
            "slug",
            name="uq_tenants_slug",
        ),
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        index=True,
    )

    company_name: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    first_name: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    last_name: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        index=True,
    )

    phone: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    website_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    street: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    house_number: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    postal_code: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    city: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    state: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    country: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        default="Germany",
    )

    language: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        default="de",
    )

    industry: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    business_category: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    projects: Mapped[list[Project]] = relationship(
        "Project",
        back_populates="tenant",
        cascade="all, delete-orphan",
    )