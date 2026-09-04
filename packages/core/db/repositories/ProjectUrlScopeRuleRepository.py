from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.core.db.models.ProjectUrlScopeRule import ProjectUrlScopeRule, ProjectUrlScopeRuleType


class ProjectUrlScopeRuleRepository:
    @staticmethod
    def find_by_project(session: Session, project_id: UUID) -> list[ProjectUrlScopeRule]:
        return list(session.scalars(select(ProjectUrlScopeRule).where(ProjectUrlScopeRule.project_id == project_id).order_by(ProjectUrlScopeRule.url)).all())

    @staticmethod
    def find(session: Session, project_id: UUID, url: str) -> ProjectUrlScopeRule | None:
        return session.scalar(select(ProjectUrlScopeRule).where(ProjectUrlScopeRule.project_id == project_id, ProjectUrlScopeRule.url == url))

    @staticmethod
    def upsert(session: Session, project_id: UUID, url: str, rule_type: ProjectUrlScopeRuleType) -> ProjectUrlScopeRule:
        rule = ProjectUrlScopeRuleRepository.find(session, project_id, url)
        if rule is None:
            rule = ProjectUrlScopeRule(project_id=project_id, url=url, rule_type=rule_type)
            session.add(rule)
        else:
            rule.rule_type = rule_type
        session.flush()
        return rule
