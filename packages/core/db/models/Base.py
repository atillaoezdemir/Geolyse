from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    """
        ROOT DECLARATIVE BASE FOR ALL SQLALCHEMY MODELS.

        Provides the metadata container and registry required by SQLAlchemy 2.0.
        All ORM models should ultimately inherit from this class.
        """
    pass

class BaseModel(Base):
    """
        ABSTRACT BASE MODEL PROVIDING COMMON AUDIT AND IDENTIFIER FIELDS.

        This class is not mapped to a table directly. It standardizes:
        - UUID primary key
        - creation / update timestamps
        - optional audit fields (created_by, updated_by)

        All persistent domain models should inherit from this to ensure consistency.
        """
    __abstract__ = True
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.now(),
        onupdate=datetime.now(),
        nullable=False,
    )
    created_by: Mapped[Optional[str]] = mapped_column(
        String,
        nullable=True,
    )
    updated_by: Mapped[Optional[str]] = mapped_column(
        String,
        nullable=True,
    )