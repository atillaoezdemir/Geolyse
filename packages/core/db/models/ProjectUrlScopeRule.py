from __future__ import annotations

import enum
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Enum as SqlEnum, ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.Project import Project


class ProjectUrlScopeRuleType(str, enum.Enum):
    INCLUDE = "include"
    EXCLUDE = "exclude"


class ProjectUrlScopeRule(BaseModel):
    __tablename__ = "project_url_scope_rules"
    __table_args__ = (UniqueConstraint("project_id", "url", name="uq_project_url_scope_rules_project_url"),)

    project_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    rule_type: Mapped[ProjectUrlScopeRuleType] = mapped_column(
        SqlEnum(ProjectUrlScopeRuleType, name="project_url_scope_rule_type_enum", native_enum=False, values_callable=lambda enum_cls: [member.value for member in enum_cls]),
        nullable=False,
    )
    project: Mapped[Project] = relationship("Project")
