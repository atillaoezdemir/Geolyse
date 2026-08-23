from __future__ import annotations

from urllib.parse import urlparse
from uuid import UUID

from sqlalchemy import select

from infra.db.session import get_session
from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMContentTypeCriterion import LLMContentTypeCriterion
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.llm_pipeline.config_service import ensure_default_llm_config
from packages.core.llm_pipeline.score_contract import AGGREGATION_METHOD, SCORE_CONTRACT_VERSION
from services.api.src.ai_pipeline.schemas import (
    AdminContentTypeDto,
    AdminCriterionDto,
    AdminPipelineConfigDto,
    AdminStepDto,
    FetchSiteResponse,
)


def get_admin_pipeline_config() -> AdminPipelineConfigDto:
    with get_session() as session:
        ensure_default_llm_config(session)
        content_types = list(
            session.scalars(select(LLMContentType).order_by(LLMContentType.sort_order)).all()
        )
        criteria = list(
            session.scalars(select(LLMCriterion).order_by(LLMCriterion.sort_order)).all()
        )
        steps = list(
            session.scalars(select(LLMCriterionStep).order_by(LLMCriterionStep.sort_order)).all()
        )
        mappings = list(session.scalars(select(LLMContentTypeCriterion)).all())

        criterion_by_id = {criterion.id: criterion for criterion in criteria}
        enabled_by_content_type: dict[UUID, list[str]] = {}
        for mapping in mappings:
            if not mapping.is_enabled:
                continue
            criterion = criterion_by_id.get(mapping.criterion_id)
            if criterion:
                enabled_by_content_type.setdefault(mapping.content_type_id, []).append(
                    criterion.code
                )

        return AdminPipelineConfigDto(
            score_contract_version=SCORE_CONTRACT_VERSION,
            aggregation_method=AGGREGATION_METHOD,
            content_types=[
                AdminContentTypeDto(
                    id=str(content_type.id),
                    code=content_type.code,
                    name=content_type.name,
                    description=content_type.description,
                    is_active=content_type.is_active,
                    enabled_criteria=enabled_by_content_type.get(content_type.id, []),
                )
                for content_type in content_types
            ],
            criteria=[
                AdminCriterionDto(
                    id=str(criterion.id),
                    code=criterion.code,
                    name=criterion.name or criterion.code,
                    description=criterion.description,
                    weight=criterion.weight,
                    is_active=criterion.is_active,
                )
                for criterion in criteria
            ],
            steps=[
                AdminStepDto(
                    id=str(step.id),
                    criterion_id=str(step.criterion_id) if step.criterion_id else None,
                    code=step.code,
                    name=step.name,
                    description=step.description,
                    prompt_template=step.prompt_template,
                    input_keys=step.input_keys,
                    parser_code=step.parser_code,
                    depends_on_step_code=step.depends_on_step_code,
                    is_active=step.is_active,
                )
                for step in steps
            ],
        )


def update_step_prompt(
    step_id: str,
    prompt_template: str,
    is_active: bool | None = None,
) -> AdminStepDto | None:
    with get_session() as session:
        ensure_default_llm_config(session)
        step = session.scalar(
            select(LLMCriterionStep).where(LLMCriterionStep.id == UUID(step_id)).limit(1)
        )
        if step is None:
            return None

        step.prompt_template = prompt_template
        if is_active is not None:
            step.is_active = is_active
        session.flush()
        return AdminStepDto(
            id=str(step.id),
            criterion_id=str(step.criterion_id) if step.criterion_id else None,
            code=step.code,
            name=step.name,
            description=step.description,
            prompt_template=step.prompt_template,
            input_keys=step.input_keys,
            parser_code=step.parser_code,
            depends_on_step_code=step.depends_on_step_code,
            is_active=step.is_active,
        )


def update_content_type_criteria(
    content_type_id: str,
    enabled_criteria: list[str],
) -> AdminContentTypeDto | None:
    with get_session() as session:
        ensure_default_llm_config(session)
        content_type = session.scalar(
            select(LLMContentType).where(LLMContentType.id == UUID(content_type_id)).limit(1)
        )
        if content_type is None:
            return None

        criteria = list(session.scalars(select(LLMCriterion)).all())
        criterion_by_code = {criterion.code: criterion for criterion in criteria}
        requested = [code for code in enabled_criteria if code in criterion_by_code]

        existing = list(
            session.scalars(
                select(LLMContentTypeCriterion).where(
                    LLMContentTypeCriterion.content_type_id == content_type.id
                )
            ).all()
        )
        existing_by_criterion_id = {mapping.criterion_id: mapping for mapping in existing}

        for mapping in existing:
            mapping.is_enabled = False

        for index, criterion_code in enumerate(requested):
            criterion = criterion_by_code[criterion_code]
            current_mapping = existing_by_criterion_id.get(criterion.id)
            if current_mapping is None:
                current_mapping = LLMContentTypeCriterion(
                    content_type_id=content_type.id,
                    criterion_id=criterion.id,
                    sort_order=index * 10,
                    is_enabled=True,
                )
                session.add(current_mapping)
            else:
                current_mapping.sort_order = index * 10
                current_mapping.is_enabled = True

        session.flush()
        return AdminContentTypeDto(
            id=str(content_type.id),
            code=content_type.code,
            name=content_type.name,
            description=content_type.description,
            is_active=content_type.is_active,
            enabled_criteria=requested,
        )


def get_or_create_site_project(
    website_url: str,
    name: str | None = None,
    sitemap_url: str | None = None,
) -> tuple[UUID, str, str, str, str]:
    normalized_url = _normalize_website_url(website_url)
    parsed = urlparse(normalized_url)
    if not parsed.hostname:
        raise ValueError("website_url must include a hostname")
    domain = parsed.hostname.lower()
    include_path = parsed.path.rstrip("/") or "/"
    project_name = name or domain

    with get_session() as session:
        project = ProjectRepository.find_by_domain(session=session, domain=domain)
        if project is None:
            project = ProjectRepository.create(
                session=session,
                name=project_name,
                domain=domain,
                base_url=normalized_url,
                website_url=normalized_url,
                sitemap_url=sitemap_url or "",
                allowed_hosts=[domain],
                include_path_prefixes=[include_path],
                exclude_path_prefixes=[],
            )
        else:
            prefixes = list(project.include_path_prefixes or [])
            if include_path not in prefixes:
                project.include_path_prefixes = [*prefixes, include_path]
            hosts = list(project.allowed_hosts or [])
            if domain not in hosts:
                project.allowed_hosts = [*hosts, domain]
            if sitemap_url:
                project.sitemap_url = sitemap_url
            project.website_url = normalized_url

        return project.id, project.name, project.domain, normalized_url, project.sitemap_url


def build_fetch_site_response(
    project_id: UUID,
    project_name: str,
    domain: str,
    website_url: str,
    discovery_limit: int,
    worker_limit: int,
    ai_runs: list[dict[str, object]] | None = None,
    pipeline_run_id: str | None = None,
    status: str | None = None,
) -> FetchSiteResponse:
    runs = ai_runs or []
    return FetchSiteResponse(
        project_id=str(project_id),
        project_name=project_name,
        domain=domain,
        website_url=website_url,
        discovery_limit=discovery_limit,
        worker_limit=worker_limit,
        ai_run_count=len(runs),
        ai_runs=runs,
        pipeline_run_id=pipeline_run_id,
        status=status,
    )


def _normalize_website_url(website_url: str) -> str:
    value = website_url.strip().rstrip(".,;")
    if not value:
        raise ValueError("website_url is required")
    if "://" not in value:
        value = f"https://{value}"
    parsed = urlparse(value)
    if not parsed.netloc:
        raise ValueError("website_url must include a valid host")
    path = parsed.path.rstrip("/")
    if path == "/":
        path = ""
    return parsed._replace(
        netloc=parsed.netloc.lower(), path=path, params="", query="", fragment=""
    ).geturl()
