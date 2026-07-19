from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class LLMCustomerInput(BaseModel):
    __tablename__ = "llm_customer_inputs"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "key",
            name="uq_llm_customer_inputs_project_id_key",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    key: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    value: Mapped[Any] = mapped_column(
        JSON,
        nullable=False,
    )
