from __future__ import annotations

import logging
from typing import Any, List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from infra.db.session import get_session
from packages.core.db.models.BenchmarkCluster import BenchmarkCluster
from packages.core.db.models.Project import Project
from packages.core.db.repositories.BenchmarkClusterRepository import BenchmarkClusterRepository
from services.api.src.benchmarks.schemas import (
    BenchmarkClusterAnalyticsDto,
    BenchmarkClusterCreateDto,
    BenchmarkClusterDto,
    BenchmarkClusterListDto,
    BenchmarkClusterMemberDto,
    BenchmarkPageMatchCreateDto,
    BenchmarkPresetTemplateDto,
    BenchmarkPresetUniversityDto,
)
from services.api.src.pipelines.schemas import PipelineRunCreateRequestDto
from services.api.src.pipelines.services import trigger_pipeline_run

logger = logging.getLogger(__name__)

PRESET_TEMPLATES: List[BenchmarkPresetTemplateDto] = [
    BenchmarkPresetTemplateDto(
        preset_key="bavaria_cs",
        title="Bavaria Computer Science Benchmark",
        description="Head-to-head comparison of Computer Science and Informatics degree programs across Bavarian universities (THWS vs TUM vs TH Nürnberg).",
        category="Computer Science",
        suggested_projects=[
            BenchmarkPresetUniversityDto(
                name="THWS - Fakultät Informatik und Wirtschaftsinformatik",
                domain="fiw.thws.de",
                website_url="https://fiw.thws.de",
                sitemap_url="https://fiw.thws.de/sitemap.xml",
                role="primary",
            ),
            BenchmarkPresetUniversityDto(
                name="TU München - Department of Informatics",
                domain="in.tum.de",
                website_url="https://www.in.tum.de",
                sitemap_url="https://www.in.tum.de/sitemap.xml",
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="TH Nürnberg - Fakultät Informatik",
                domain="th-nuernberg.de",
                website_url="https://www.th-nuernberg.de",
                sitemap_url="https://www.th-nuernberg.de/sitemap.xml",
                role="competitor",
            ),
        ],
    ),
    BenchmarkPresetTemplateDto(
        preset_key="applied_sciences_de",
        title="Applied Sciences Leaders (HAW Benchmark)",
        description="Comprehensive GEO positioning comparison across top German Universities of Applied Sciences (THWS vs Hochschule München vs OTH Regensburg).",
        category="Applied Universities",
        suggested_projects=[
            BenchmarkPresetUniversityDto(
                name="THWS Würzburg-Schweinfurt",
                domain="thws.de",
                website_url="https://www.thws.de",
                sitemap_url="https://www.thws.de/sitemap.xml",
                role="primary",
            ),
            BenchmarkPresetUniversityDto(
                name="Hochschule München (HM)",
                domain="hm.edu",
                website_url="https://www.hm.edu",
                sitemap_url="https://www.hm.edu/sitemap.xml",
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="OTH Regensburg",
                domain="oth-regensburg.de",
                website_url="https://www.oth-regensburg.de",
                sitemap_url="https://www.oth-regensburg.de/sitemap.xml",
                role="competitor",
            ),
        ],
    ),
    BenchmarkPresetTemplateDto(
        preset_key="ai_and_tech",
        title="AI & Technical Innovation Benchmark",
        description="Evaluating generative visibility, curriculum transparency, and AI research discoverability against premier technical institutions.",
        category="Tech & Innovation",
        suggested_projects=[
            BenchmarkPresetUniversityDto(
                name="THWS - Applied AI & CS",
                domain="fiw.thws.de",
                website_url="https://fiw.thws.de",
                role="primary",
            ),
            BenchmarkPresetUniversityDto(
                name="Karlsruhe Institute of Technology (KIT)",
                domain="kit.edu",
                website_url="https://www.kit.edu",
                role="competitor",
            ),
            BenchmarkPresetUniversityDto(
                name="RWTH Aachen University",
                domain="rwth-aachen.de",
                website_url="https://www.rwth-aachen.de",
                role="competitor",
            ),
        ],
    ),
]


def list_benchmark_presets() -> List[BenchmarkPresetTemplateDto]:
    return PRESET_TEMPLATES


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

    if existing:
        if not existing.allowed_hosts:
            existing.allowed_hosts = [existing.domain]
        return existing

    hosts = [domain]
    if p_dto.domain and p_dto.domain not in hosts:
        hosts.append(p_dto.domain)
    if "tum.de" in domain or "tum.de" in p_dto.domain:
        hosts.extend(["in.tum.de", "www.in.tum.de", "cit.tum.de", "www.cit.tum.de", "tum.de", "www.tum.de"])

    new_proj = ProjectRepository.create(
        session=session,
        name=p_dto.name,
        domain=domain,
        base_url=base_url,
        website_url=website_url,
        sitemap_url=p_dto.sitemap_url or "",
        allowed_hosts=list(dict.fromkeys(hosts)),
        max_urls=100,
        max_depth=3,
        max_pdfs=10,
        max_pdfs_per_page=3,
    )
    return new_proj


def create_benchmark_cluster(dto: BenchmarkClusterCreateDto) -> BenchmarkClusterDto:
    with get_session() as session:
        project_configs: list[dict[str, Any]] = []

        if dto.preset_key and not dto.projects:
            preset = next((p for p in PRESET_TEMPLATES if p.preset_key == dto.preset_key), None)
            if preset:
                for idx, item in enumerate(preset.suggested_projects):
                    proj = _ensure_project_exists(session, item)
                    project_configs.append({
                        "project_id": proj.id,
                        "role": item.role,
                        "sort_order": idx,
                    })
        else:
            for cfg in dto.projects:
                project_configs.append({
                    "project_id": cfg.project_id,
                    "role": cfg.role,
                    "sort_order": cfg.sort_order,
                })

        cluster = BenchmarkClusterRepository.create_cluster(
            session,
            name=dto.name,
            description=dto.description,
            preset_key=dto.preset_key,
            project_configs=project_configs,
        )

        return _build_cluster_dto(cluster)


def get_benchmark_cluster(cluster_id: UUID) -> BenchmarkClusterDto:
    with get_session() as session:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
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
                    request=PipelineRunCreateRequestDto(project_id=cp.project.id),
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


def _build_cluster_dto(cluster: BenchmarkCluster) -> BenchmarkClusterDto:
    members = [
        BenchmarkClusterMemberDto(
            project_id=cp.project.id,
            name=cp.project.name,
            domain=cp.project.domain,
            website_url=cp.project.website_url,
            role=cp.role,
            sort_order=cp.sort_order,
        )
        for cp in cluster.projects
    ]

    return BenchmarkClusterDto(
        id=cluster.id,
        name=cluster.name,
        description=cluster.description,
        preset_key=cluster.preset_key,
        members=members,
        created_at=cluster.created_at,
        updated_at=cluster.updated_at,
    )
