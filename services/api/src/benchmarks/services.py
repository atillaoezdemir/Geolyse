from __future__ import annotations

import logging
from typing import Any, List, Optional
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from infra.db.session import get_session
from packages.core.db.models.BenchmarkCluster import BenchmarkCluster
from packages.core.db.models.BenchmarkPreset import BenchmarkPreset
from packages.core.db.models.BenchmarkPresetProject import BenchmarkPresetProject
from packages.core.db.models.Project import Project
from packages.core.db.repositories.BenchmarkClusterRepository import BenchmarkClusterRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.curriculum_data import get_curriculum_signal_for_domain
from services.api.src.benchmarks.schemas import (
    BenchmarkClusterAnalyticsDto,
    BenchmarkClusterCreateDto,
    BenchmarkClusterUpdateDto,
    BenchmarkClusterDto,
    BenchmarkClusterListDto,
    BenchmarkClusterMemberDto,
    BenchmarkMemberConfigUpdateDto,
    BenchmarkPageMatchCreateDto,
    BenchmarkPresetTemplateDto,
    BenchmarkPresetUniversityDto,
    BenchmarkPresetSaveDto,
    CurriculumMatrixResponseDto,
    CurriculumProgramComparisonDto,
    CurriculumSignalDto,
    CurriculumSignalUpdateDto,
)
from services.api.src.pipelines.schemas import PipelineRunCreateRequestDto
from services.api.src.pipelines.services import trigger_pipeline_run

logger = logging.getLogger(__name__)

PRESET_TEMPLATES: List[BenchmarkPresetTemplateDto] = [
    BenchmarkPresetTemplateDto(
        preset_key="bavaria_cs",
        title="Bavaria Computer Science Benchmark",
        description="Head-to-head comparison of Computer Science and Informatics degree programs across Bavarian universities (THWS vs TUM vs TH Nürnberg vs HM München).",
        category="Computer Science",
        discipline="informatik",
        suggested_projects=[
            BenchmarkPresetUniversityDto(
                name="THWS - Fakultät Informatik und Wirtschaftsinformatik",
                domain="fiw.thws.de",
                website_url="https://fiw.thws.de",
                sitemap_url="https://fiw.thws.de/sitemap.xml",
                faculty_name="FIW",
                include_path_prefixes=["/"],
                allowed_hosts=["fiw.thws.de", "www.fiw.thws.de", "thws.de", "www.thws.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="primary",
            ),
            BenchmarkPresetUniversityDto(
                name="TU München - Department of Informatics (CIT)",
                domain="cit.tum.de",
                website_url="https://www.cit.tum.de/in/",
                sitemap_url="https://www.cit.tum.de/sitemap.xml",
                faculty_name="CIT Informatics",
                include_path_prefixes=["/in/", "/cit/studium/"],
                allowed_hosts=["cit.tum.de", "www.cit.tum.de", "in.tum.de", "www.in.tum.de", "tum.de", "www.tum.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="TH Nürnberg - Fakultät Informatik",
                domain="th-nuernberg.de",
                website_url="https://www.th-nuernberg.de/fakultaeten/in/",
                sitemap_url="https://www.th-nuernberg.de/sitemap.xml",
                faculty_name="Fakultät IN",
                include_path_prefixes=["/fakultaeten/in/"],
                allowed_hosts=["th-nuernberg.de", "www.th-nuernberg.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="Hochschule München - Fakultät für Informatik und Mathematik",
                domain="cs.hm.edu",
                website_url="https://www.cs.hm.edu/",
                sitemap_url="https://www.cs.hm.edu/sitemap.xml",
                faculty_name="Fakultät 07 CS",
                include_path_prefixes=["/"],
                allowed_hosts=["cs.hm.edu", "www.cs.hm.edu", "hm.edu", "www.hm.edu"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
        ],
    ),
    BenchmarkPresetTemplateDto(
        preset_key="wuerzburg_franken_tech",
        title="Würzburg & Franconia Regional Tech Benchmark",
        description="Regional university vs HAW positioning in Northern Bavaria (THWS vs Uni Würzburg vs Uni Bamberg).",
        category="Business Information Systems",
        discipline="wirtschaftsinformatik",
        suggested_projects=[
            BenchmarkPresetUniversityDto(
                name="THWS - Fakultät Informatik und Wirtschaftsinformatik",
                domain="fiw.thws.de",
                website_url="https://fiw.thws.de",
                faculty_name="FIW",
                include_path_prefixes=["/"],
                allowed_hosts=["fiw.thws.de", "www.fiw.thws.de", "thws.de", "www.thws.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="primary",
            ),
            BenchmarkPresetUniversityDto(
                name="Uni Würzburg (JMU) - Institut für Informatik",
                domain="informatik.uni-wuerzburg.de",
                website_url="https://www.informatik.uni-wuerzburg.de/",
                faculty_name="Institut für Informatik",
                include_path_prefixes=["/"],
                allowed_hosts=["informatik.uni-wuerzburg.de", "www.informatik.uni-wuerzburg.de", "uni-wuerzburg.de", "www.uni-wuerzburg.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="TH Nürnberg - Wirtschaftsinformatik",
                domain="th-nuernberg.de",
                website_url="https://www.th-nuernberg.de/studiengang/wirtschaftsinformatik-bsc/",
                include_path_prefixes=["/studiengang/wirtschaftsinformatik-bsc/"],
                allowed_hosts=["th-nuernberg.de", "www.th-nuernberg.de"],
                max_urls=25, max_depth=3, max_pdfs=5, role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="Uni Bamberg - Fakultät WIAI",
                domain="uni-bamberg.de",
                website_url="https://www.uni-bamberg.de/wiai/",
                faculty_name="Fakultät WIAI",
                include_path_prefixes=["/wiai/"],
                allowed_hosts=["uni-bamberg.de", "www.uni-bamberg.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
        ],
    ),
    BenchmarkPresetTemplateDto(
        preset_key="applied_sciences_cs",
        title="Bavarian Applied Sciences CS League (HAW / TH)",
        description="Comparative analytics across Bavarian technical universities of applied sciences.",
        category="Applied Universities",
        discipline="informatik",
        suggested_projects=[
            BenchmarkPresetUniversityDto(
                name="THWS - Fakultät Informatik und Wirtschaftsinformatik",
                domain="fiw.thws.de",
                website_url="https://fiw.thws.de",
                faculty_name="FIW",
                include_path_prefixes=["/"],
                allowed_hosts=["fiw.thws.de", "www.fiw.thws.de", "thws.de", "www.thws.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="primary",
            ),
            BenchmarkPresetUniversityDto(
                name="OTH Regensburg - Fakultät Informatik und Mathematik",
                domain="oth-regensburg.de",
                website_url="https://www.oth-regensburg.de/fakultaeten/informatik-und-mathematik",
                faculty_name="Fakultät IM",
                include_path_prefixes=["/fakultaeten/informatik-und-mathematik/"],
                allowed_hosts=["oth-regensburg.de", "www.oth-regensburg.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="TH Deggendorf - Faculty of Applied Computer Science & AI",
                domain="th-deg.de",
                website_url="https://www.th-deg.de/ai-m",
                faculty_name="Faculty AI & CS",
                include_path_prefixes=["/ai-m", "/studium/"],
                allowed_hosts=["th-deg.de", "www.th-deg.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
        ],
    ),
    BenchmarkPresetTemplateDto(
        preset_key="ai_and_tech",
        title="Applied AI & Tech Innovation Benchmark",
        description="Evaluating generative discoverability and curriculum depth for Applied Artificial Intelligence programs.",
        category="Tech & AI",
        discipline="informatik",
        suggested_projects=[
            BenchmarkPresetUniversityDto(
                name="THWS - Applied AI & Computer Science",
                domain="fiw.thws.de",
                website_url="https://fiw.thws.de",
                faculty_name="Applied AI",
                include_path_prefixes=["/"],
                allowed_hosts=["fiw.thws.de", "www.fiw.thws.de", "thws.de", "www.thws.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="primary",
            ),
            BenchmarkPresetUniversityDto(
                name="TU München - CIT Department of Informatics",
                domain="cit.tum.de",
                website_url="https://www.cit.tum.de/in/",
                faculty_name="CIT AI & CS",
                include_path_prefixes=["/in/", "/cit/studium/"],
                allowed_hosts=["cit.tum.de", "www.cit.tum.de", "in.tum.de", "www.in.tum.de", "tum.de", "www.tum.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="TH Deggendorf - Applied AI & Data Science",
                domain="th-deg.de",
                website_url="https://www.th-deg.de/ai-m",
                faculty_name="Applied AI",
                include_path_prefixes=["/ai-m"],
                allowed_hosts=["th-deg.de", "www.th-deg.de"],
                max_urls=25,
                max_depth=3,
                max_pdfs=5,
                role="competitor",
            ),
        ],
    ),
]

# The small E-Commerce cohort is deliberate: both institutions have curated,
# programme-level curriculum signals, unlike broad faculty pages.
PRESET_TEMPLATES.append(BenchmarkPresetTemplateDto(
    preset_key="ecommerce_degree",
    title="E-Commerce Degree Benchmark",
    description="Programme-level comparison of THWS E-Commerce and FH Wedel E-Commerce.",
    category="E-Commerce",
    discipline="ecommerce",
    suggested_projects=[
        BenchmarkPresetUniversityDto(name="THWS - E-Commerce", domain="fiw.thws.de", website_url="https://fiw.thws.de/studium/bachelor-e-commerce-bec/", include_path_prefixes=["/studium/bachelor-e-commerce-bec/"], allowed_hosts=["fiw.thws.de", "www.fiw.thws.de", "thws.de", "www.thws.de"], max_urls=25, max_depth=3, max_pdfs=5, role="primary"),
        BenchmarkPresetUniversityDto(name="FH Wedel - E-Commerce", domain="fh-wedel.de", website_url="https://www.fh-wedel.de/bewerben/bachelor/e-commerce/", include_path_prefixes=["/bewerben/bachelor/e-commerce/"], allowed_hosts=["fh-wedel.de", "www.fh-wedel.de"], max_urls=25, max_depth=3, max_pdfs=5, role="competitor"),
    ],
))
PRESET_TEMPLATES.append(BenchmarkPresetTemplateDto(
    preset_key="it_security_degree",
    title="IT Security Degree Benchmark",
    description="Applied IT-security comparison of THWS and TH Nürnberg.",
    category="IT Security",
    discipline="it_sicherheit",
    suggested_projects=[
        BenchmarkPresetUniversityDto(name="THWS - IT Security", domain="fiw.thws.de", website_url="https://fiw.thws.de/", include_path_prefixes=["/"], allowed_hosts=["fiw.thws.de", "www.fiw.thws.de", "thws.de", "www.thws.de"], max_urls=25, max_depth=3, max_pdfs=5, role="primary"),
        BenchmarkPresetUniversityDto(name="TH Nürnberg - IT Security", domain="th-nuernberg.de", website_url="https://www.th-nuernberg.de/", include_path_prefixes=["/"], allowed_hosts=["th-nuernberg.de", "www.th-nuernberg.de"], max_urls=25, max_depth=3, max_pdfs=5, role="competitor"),
    ],
))


def list_benchmark_presets() -> List[BenchmarkPresetTemplateDto]:
    with get_session() as session:
        saved = session.execute(select(BenchmarkPreset).order_by(BenchmarkPreset.created_at.desc())).scalars().all()
        return [*PRESET_TEMPLATES, *[_build_saved_preset_dto(item) for item in saved]]


def _build_saved_preset_dto(preset: BenchmarkPreset) -> BenchmarkPresetTemplateDto:
    return BenchmarkPresetTemplateDto(
        id=preset.id, preset_key=f"workspace:{preset.id}", title=preset.name,
        description=preset.description or "", category=preset.category, discipline=preset.discipline,
        source="workspace",
        suggested_projects=[BenchmarkPresetUniversityDto(
            name=item.project.name, domain=item.project.domain,
            website_url=item.website_url or item.project.website_url,
            sitemap_url=item.sitemap_url or item.project.sitemap_url,
            role=item.role, include_path_prefixes=item.include_path_prefixes or ["/"],
            exclude_path_prefixes=item.exclude_path_prefixes or [],
            allowed_hosts=item.allowed_hosts or [item.project.domain],
            max_urls=item.max_urls or item.project.max_urls,
            max_depth=item.max_depth or item.project.max_depth,
            max_pdfs=item.max_pdfs or item.project.max_pdfs,
        ) for item in preset.projects],
    )


def _member_scope_config(project_id: UUID, item: Any, role: str, sort_order: int) -> dict[str, Any]:
    return {
        "project_id": project_id, "role": role, "sort_order": sort_order,
        "website_url": item.website_url, "sitemap_url": item.sitemap_url,
        "allowed_hosts": item.allowed_hosts or [],
        "include_path_prefixes": item.include_path_prefixes or [],
        "exclude_path_prefixes": item.exclude_path_prefixes or [],
        "max_urls": item.max_urls, "max_depth": item.max_depth, "max_pdfs": item.max_pdfs,
    }


def _member_crawl_override(member: Any) -> dict[str, Any]:
    project = member.project
    return {
        "website_url": member.website_url or project.website_url,
        "sitemap_url": member.sitemap_url or project.sitemap_url,
        "allowed_hosts": member.allowed_hosts or project.allowed_hosts,
        "include_path_prefixes": member.include_path_prefixes or project.include_path_prefixes,
        "exclude_path_prefixes": member.exclude_path_prefixes or project.exclude_path_prefixes,
        "max_urls": member.max_urls or project.max_urls,
        "max_depth": member.max_depth or project.max_depth,
        "max_pdfs": member.max_pdfs or project.max_pdfs,
    }


def save_workspace_preset(dto: BenchmarkPresetSaveDto) -> BenchmarkPresetTemplateDto:
    with get_session() as session:
        preset = BenchmarkPreset(name=dto.name, description=dto.description, discipline=dto.discipline, category=dto.category)
        session.add(preset)
        session.flush()
        for index, config in enumerate(dto.projects):
            if config.project_id is None:
                raise ValueError("Workspace presets require existing projects")
            project = session.get(Project, config.project_id)
            if not project:
                raise ValueError("Preset project not found")
            session.add(BenchmarkPresetProject(
                preset_id=preset.id, project_id=project.id, role=config.role, sort_order=config.sort_order or index,
                website_url=config.website_url or project.website_url, sitemap_url=config.sitemap_url or project.sitemap_url,
                allowed_hosts=config.allowed_hosts or project.allowed_hosts,
                include_path_prefixes=config.include_path_prefixes or project.include_path_prefixes,
                exclude_path_prefixes=config.exclude_path_prefixes or project.exclude_path_prefixes,
                max_urls=config.max_urls or project.max_urls, max_depth=config.max_depth or project.max_depth,
                max_pdfs=config.max_pdfs or project.max_pdfs,
            ))
        session.flush()
        session.refresh(preset)
        return _build_saved_preset_dto(preset)


def delete_workspace_preset(preset_id: UUID) -> bool:
    with get_session() as session:
        preset = session.get(BenchmarkPreset, preset_id)
        if not preset:
            return False
        session.delete(preset)
        return True


def update_workspace_preset(preset_id: UUID, dto: BenchmarkPresetSaveDto) -> BenchmarkPresetTemplateDto:
    with get_session() as session:
        preset = session.get(BenchmarkPreset, preset_id)
        if not preset:
            raise ValueError("Workspace preset not found")
        preset.name, preset.description = dto.name, dto.description
        preset.discipline, preset.category = dto.discipline, dto.category
        session.execute(delete(BenchmarkPresetProject).where(BenchmarkPresetProject.preset_id == preset_id))
        for index, config in enumerate(dto.projects):
            if config.project_id is None:
                raise ValueError("Workspace presets require existing projects")
            project = session.get(Project, config.project_id)
            if not project:
                raise ValueError("Preset project not found")
            session.add(BenchmarkPresetProject(
                preset_id=preset.id, project_id=project.id, role=config.role, sort_order=config.sort_order or index,
                website_url=config.website_url or project.website_url, sitemap_url=config.sitemap_url or project.sitemap_url,
                allowed_hosts=config.allowed_hosts or project.allowed_hosts, include_path_prefixes=config.include_path_prefixes or project.include_path_prefixes,
                exclude_path_prefixes=config.exclude_path_prefixes or project.exclude_path_prefixes,
                max_urls=config.max_urls or project.max_urls, max_depth=config.max_depth or project.max_depth, max_pdfs=config.max_pdfs or project.max_pdfs,
            ))
        session.flush()
        session.refresh(preset)
        return _build_saved_preset_dto(preset)


def _ensure_project_exists(session: Session, p_dto: BenchmarkPresetUniversityDto) -> Project:
    from packages.core.db.repositories.ProjectRepository import ProjectRepository
    from services.api.src.project.services import _normalize_website_url

    try:
        website_url, domain, base_url = _normalize_website_url(p_dto.website_url)
    except Exception:
        domain = p_dto.domain.lower().strip()
        website_url = p_dto.website_url.strip()
        base_url = p_dto.website_url.strip()

    existing = session.execute(
        select(Project).where(
            (Project.domain == domain)
            | (Project.domain == p_dto.domain)
            | (Project.website_url == website_url)
            | (Project.website_url == p_dto.website_url)
        )
    ).scalars().first()

    hosts = list(p_dto.allowed_hosts or [])
    if domain not in hosts:
        hosts.append(domain)
    if p_dto.domain and p_dto.domain not in hosts:
        hosts.append(p_dto.domain)
    if "tum.de" in domain or "tum.de" in p_dto.domain:
        hosts.extend(["in.tum.de", "www.in.tum.de", "cit.tum.de", "www.cit.tum.de", "tum.de", "www.tum.de"])

    if existing:
        # A pre-existing project is shared across clusters. Scope changes must
        # remain on BenchmarkClusterProject and never overwrite it here.
        return existing

    new_proj = ProjectRepository.create(
        session=session,
        name=p_dto.name,
        domain=domain,
        base_url=base_url,
        website_url=website_url,
        sitemap_url=p_dto.sitemap_url or "",
        include_path_prefixes=p_dto.include_path_prefixes or ["/"],
        exclude_path_prefixes=p_dto.exclude_path_prefixes or [],
        allowed_hosts=list(dict.fromkeys(hosts)),
        max_urls=p_dto.max_urls or 25,
        max_depth=p_dto.max_depth or 3,
        max_pdfs=p_dto.max_pdfs or 5,
        max_pdfs_per_page=3,
    )
    return new_proj


def update_benchmark_member_config(
    cluster_id: UUID,
    project_id: UUID,
    dto: BenchmarkMemberConfigUpdateDto,
) -> BenchmarkClusterMemberDto:
    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if not cluster:
            raise ValueError("Benchmark cluster not found")

        member_row = next((cp for cp in cluster.projects if cp.project_id == project_id), None)
        if not member_row:
            raise ValueError("Project is not a member of this benchmark cluster")

        if dto.website_url is not None:
            member_row.website_url = dto.website_url.strip()
        if dto.include_path_prefixes is not None:
            member_row.include_path_prefixes = dto.include_path_prefixes
        if dto.exclude_path_prefixes is not None:
            member_row.exclude_path_prefixes = dto.exclude_path_prefixes
        if dto.allowed_hosts is not None:
            member_row.allowed_hosts = dto.allowed_hosts
        if dto.max_urls is not None:
            member_row.max_urls = dto.max_urls
        if dto.max_depth is not None:
            member_row.max_depth = dto.max_depth
        if dto.max_pdfs is not None:
            member_row.max_pdfs = dto.max_pdfs

        session.flush()

        return _member_dto(member_row)


def add_benchmark_member(cluster_id: UUID, project_id: UUID) -> BenchmarkClusterMemberDto:
    """Add a project as a competitor, preserving shared project data."""
    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if cluster is None:
            raise ValueError("Benchmark cluster not found")
        project = ProjectRepository.find_by_id(session, project_id)
        if project is None:
            raise ValueError("Project not found")
        existing = next((member for member in cluster.projects if member.project_id == project_id), None)
        if existing is not None:
            return _member_dto(existing)
        next_order = max((member.sort_order for member in cluster.projects), default=-1) + 1
        member = BenchmarkClusterRepository.add_project(
            session,
            cluster_id=cluster_id,
            project_id=project_id,
            role="competitor",
            sort_order=next_order,
        )
        return _member_dto(member)


def remove_benchmark_member(cluster_id: UUID, project_id: UUID) -> bool:
    """Remove only a competitor membership; never delete the project itself."""
    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if cluster is None:
            raise ValueError("Benchmark cluster not found")
        member = next((item for item in cluster.projects if item.project_id == project_id), None)
        if member is None:
            raise ValueError("Project is not a member of this benchmark cluster")
        if member.role == "primary":
            raise ValueError("The primary project cannot be removed from a benchmark cluster")
        if sum(item.role == "competitor" for item in cluster.projects) <= 1:
            raise ValueError("A benchmark cluster must keep at least one competitor project")
        return BenchmarkClusterRepository.remove_project(session, cluster_id, project_id)


def create_benchmark_cluster(dto: BenchmarkClusterCreateDto) -> BenchmarkClusterDto:
    with get_session() as session:
        project_configs: list[dict[str, Any]] = []

        if dto.preset_key and not dto.projects:
            template = next((p for p in PRESET_TEMPLATES if p.preset_key == dto.preset_key), None)
            if template:
                for idx, template_project in enumerate(template.suggested_projects):
                    proj = _ensure_project_exists(session, template_project)
                    project_configs.append({
                        "project_id": proj.id,
                        "role": template_project.role,
                        "sort_order": idx,
                        "website_url": template_project.website_url,
                        "sitemap_url": template_project.sitemap_url,
                        "include_path_prefixes": template_project.include_path_prefixes,
                        "exclude_path_prefixes": template_project.exclude_path_prefixes,
                        "allowed_hosts": template_project.allowed_hosts,
                        "max_urls": template_project.max_urls,
                        "max_depth": template_project.max_depth,
                        "max_pdfs": template_project.max_pdfs,
                    })
        elif dto.saved_preset_id:
            saved_preset = session.get(BenchmarkPreset, dto.saved_preset_id)
            if not saved_preset:
                raise ValueError("Workspace preset not found")
            dto.discipline = saved_preset.discipline
            for preset_project in saved_preset.projects:
                project_configs.append(
                    _member_scope_config(
                        preset_project.project_id,
                        preset_project,
                        preset_project.role,
                        preset_project.sort_order,
                    )
                )
        else:
            for idx, cfg in enumerate(dto.projects):
                if cfg.project_id is not None:
                    p_id = cfg.project_id
                elif cfg.website_url and cfg.name:
                    item_dto = BenchmarkPresetUniversityDto(
                        name=cfg.name,
                        domain=cfg.domain or "",
                        website_url=cfg.website_url,
                        sitemap_url=cfg.sitemap_url,
                        include_path_prefixes=cfg.include_path_prefixes or ["/"],
                        exclude_path_prefixes=cfg.exclude_path_prefixes or [],
                        allowed_hosts=cfg.allowed_hosts or [],
                        max_urls=cfg.max_urls or 25,
                        max_depth=cfg.max_depth or 3,
                        max_pdfs=cfg.max_pdfs or 5,
                        role=cfg.role,
                    )
                    created_proj = _ensure_project_exists(session, item_dto)
                    p_id = created_proj.id
                else:
                    continue

                project_configs.append({
                    "project_id": p_id,
                    "role": cfg.role,
                    "sort_order": cfg.sort_order if cfg.sort_order is not None else idx,
                    "website_url": cfg.website_url,
                    "sitemap_url": cfg.sitemap_url,
                    "include_path_prefixes": cfg.include_path_prefixes,
                    "exclude_path_prefixes": cfg.exclude_path_prefixes,
                    "allowed_hosts": cfg.allowed_hosts,
                    "max_urls": cfg.max_urls,
                    "max_depth": cfg.max_depth,
                    "max_pdfs": cfg.max_pdfs,
                })

        cluster = BenchmarkClusterRepository.create_cluster(
            session,
            name=dto.name,
            description=dto.description,
            preset_key=dto.preset_key,
            discipline=dto.discipline,
            project_configs=project_configs,
        )

        return _build_cluster_dto(cluster)


def get_benchmark_cluster(cluster_id: UUID) -> BenchmarkClusterDto:
    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if not cluster:
            raise ValueError("Benchmark cluster not found")
        return _build_cluster_dto(cluster)


def update_benchmark_cluster(
    cluster_id: UUID,
    dto: BenchmarkClusterUpdateDto,
) -> BenchmarkClusterDto:
    with get_session() as session:
        cluster = BenchmarkClusterRepository.update_cluster(
            session,
            cluster_id,
            name=dto.name.strip() if dto.name is not None else None,
            description=(dto.description.strip() or None) if dto.description is not None else None,
            description_is_set="description" in dto.__fields_set__,
            discipline=dto.discipline.strip() if dto.discipline is not None else None,
        )
        if not cluster:
            raise ValueError("Benchmark cluster not found")
        return _build_cluster_dto(cluster)


def list_benchmark_clusters() -> BenchmarkClusterListDto:
    with get_session() as session:
        clusters = BenchmarkClusterRepository.list_clusters(session)
        items = [_build_cluster_dto(c) for c in clusters]
        return BenchmarkClusterListDto(clusters=items, total_count=len(items))


def delete_benchmark_cluster(cluster_id: UUID) -> bool:
    with get_session() as session:
        return BenchmarkClusterRepository.delete_cluster(session, cluster_id)


def get_benchmark_analytics(cluster_id: UUID) -> BenchmarkClusterAnalyticsDto:
    with get_session() as session:
        raw_data = BenchmarkClusterRepository.get_cluster_comparative_analytics(session, cluster_id)
        if not raw_data:
            raise ValueError("Benchmark cluster analytics could not be retrieved")
        return BenchmarkClusterAnalyticsDto(**raw_data)


def trigger_cluster_pipeline_analysis(cluster_id: UUID) -> List[dict[str, Any]]:
    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if not cluster:
            raise ValueError("Benchmark cluster not found")

        triggered_runs = []
        for cp in cluster.projects:
            try:
                run_dto = trigger_pipeline_run(
                    pipeline_name="project_analysis",
                    request=PipelineRunCreateRequestDto(
                        project_id=cp.project.id,
                        crawl_config_override=_member_crawl_override(cp),
                    ),
                )
                triggered_runs.append({
                    "project_id": str(cp.project.id),
                    "project_name": cp.project.name,
                    "pipeline_run_id": str(run_dto.id),
                    "status": "triggered",
                })
            except Exception as exc:
                logger.warning(f"Could not trigger analysis for project {cp.project.id}: {exc}")
                triggered_runs.append({
                    "project_id": str(cp.project.id),
                    "project_name": cp.project.name,
                    "error": str(exc),
                    "status": "failed",
                })

        return triggered_runs


def save_cluster_page_match(cluster_id: UUID, dto: BenchmarkPageMatchCreateDto) -> dict[str, Any]:
    with get_session() as session:
        match = BenchmarkClusterRepository.save_page_match(
            session,
            cluster_id=cluster_id,
            primary_page_id=dto.primary_page_id,
            competitor_page_id=dto.competitor_page_id,
            match_type=dto.match_type,
            notes=dto.notes,
        )
        return {"match_id": str(match.id), "status": "saved"}


_CUSTOM_CURRICULUM_OVERRIDES: dict[str, dict[str, Any]] = {}


def get_cluster_curriculum_matrix(cluster_id: UUID, discipline: str = "informatik") -> CurriculumMatrixResponseDto:
    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if not cluster:
            raise ValueError("Benchmark cluster not found")

        disc = cluster.discipline.lower().strip()
        all_members: list[CurriculumProgramComparisonDto] = []
        primary_inst: Optional[CurriculumProgramComparisonDto] = None
        competitors: list[CurriculumProgramComparisonDto] = []

        for cp in cluster.projects:
            proj = cp.project
            sig = get_curriculum_signal_for_domain(proj.domain, disc)
            if sig:
                sig_dict = sig.dict()
            else:
                sig_dict = {
                    "degree": "Bachelor of Science (B.Sc.)",
                    "standard_semesters": 7,
                    "ects": 210,
                    "praxissemester_info": "Informationen werden erfasst",
                    "has_mandatory_internship": False,
                    "internship_weeks": None,
                    "vorpraxis_info": "Nicht erforderlich",
                    "admission_status": "Zulassungsfrei",
                    "is_nc_free": True,
                    "application_window": "Wintersemester",
                    "intakes": ["Wintersemester"],
                    "study_model": "Vollzeitstudium",
                    "twin_or_international": "Internationale Partnerhochschulen",
                    "semester_fee": "Regulärer Semesterbeitrag",
                    "campus_location": proj.name,
                    "accreditation": "Akkreditiert",
                    "career_profiles": ["Informatiker", "Softwareentwickler"],
                    "geo_positioning_summary": f"Studiengang an {proj.name} ({proj.domain}).",
                    "evidence_source_url": proj.website_url,
                    "last_verified_date": "2026",
                }

            # Apply any custom runtime overrides saved by user
            override_key = f"{cluster_id}_{proj.id}_{disc}"
            if override_key in _CUSTOM_CURRICULUM_OVERRIDES:
                for k, v in _CUSTOM_CURRICULUM_OVERRIDES[override_key].items():
                    if v is not None:
                        sig_dict[k] = v

            dto_item = CurriculumProgramComparisonDto(
                project_id=str(proj.id),
                name=proj.name,
                domain=proj.domain,
                website_url=proj.website_url,
                role=cp.role,
                sort_order=cp.sort_order,
                signal=CurriculumSignalDto(**sig_dict),
            )

            all_members.append(dto_item)
            if cp.role == "primary" and primary_inst is None:
                primary_inst = dto_item
            else:
                competitors.append(dto_item)

        if not primary_inst and all_members:
            primary_inst = all_members[0]

        return CurriculumMatrixResponseDto(
            cluster_id=str(cluster_id),
            discipline=disc,
            available_disciplines=[disc],
            primary_institution=primary_inst,
            competitors=competitors,
            all_members=all_members,
        )


def update_cluster_curriculum_signal(
    cluster_id: UUID,
    project_id: UUID,
    discipline: str,
    dto: CurriculumSignalUpdateDto,
) -> CurriculumSignalDto:
    disc = discipline.lower().strip()
    override_key = f"{cluster_id}_{project_id}_{disc}"
    if override_key not in _CUSTOM_CURRICULUM_OVERRIDES:
        _CUSTOM_CURRICULUM_OVERRIDES[override_key] = {}

    updates = {k: v for k, v in dto.dict().items() if v is not None}
    _CUSTOM_CURRICULUM_OVERRIDES[override_key].update(updates)

    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if not cluster:
            raise ValueError("Benchmark cluster not found")
        member_row = next((cp for cp in cluster.projects if cp.project_id == project_id), None)
        if not member_row:
            raise ValueError("Project not found in benchmark cluster")

        base_sig = get_curriculum_signal_for_domain(member_row.project.domain, disc)
        sig_dict = base_sig.dict() if base_sig else {}
        sig_dict.update(_CUSTOM_CURRICULUM_OVERRIDES[override_key])

        return CurriculumSignalDto(**sig_dict)


def _member_dto(member: Any) -> BenchmarkClusterMemberDto:
    project = member.project
    return BenchmarkClusterMemberDto(
        project_id=project.id,
        name=project.name,
        domain=project.domain,
        website_url=member.website_url or project.website_url,
        role=member.role,
        sort_order=member.sort_order,
        sitemap_url=member.sitemap_url or project.sitemap_url,
        include_path_prefixes=member.include_path_prefixes or ["/"],
        exclude_path_prefixes=member.exclude_path_prefixes or [],
        allowed_hosts=member.allowed_hosts or [project.domain],
        max_urls=member.max_urls or 25,
        max_depth=member.max_depth or 3,
        max_pdfs=member.max_pdfs or 5,
    )


def _build_cluster_dto(cluster: BenchmarkCluster) -> BenchmarkClusterDto:
    members = [
        _member_dto(cp)
        for cp in cluster.projects
    ]

    return BenchmarkClusterDto(
        id=cluster.id,
        name=cluster.name,
        description=cluster.description,
        preset_key=cluster.preset_key,
        discipline=cluster.discipline,
        members=members,
        created_at=cluster.created_at,
        updated_at=cluster.updated_at,
    )
