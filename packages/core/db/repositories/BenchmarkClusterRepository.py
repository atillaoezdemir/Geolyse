from __future__ import annotations

from typing import Any, Sequence
from urllib.parse import urlparse
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, selectinload

from packages.core.db.models.BenchmarkCluster import BenchmarkCluster
from packages.core.db.models.BenchmarkClusterProject import BenchmarkClusterProject
from packages.core.db.models.BenchmarkPageMatch import BenchmarkPageMatch
from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.URL import URL


class BenchmarkClusterRepository:
    """Repository for managing multi-project benchmark clusters, matches, and comparative analytics."""

    @staticmethod
    def create_cluster(
        session: Session,
        *,
        name: str,
        description: str | None = None,
        preset_key: str | None = None,
        project_configs: list[dict[str, Any]] | None = None,
    ) -> BenchmarkCluster:
        cluster = BenchmarkCluster(
            name=name,
            description=description,
            preset_key=preset_key,
        )
        session.add(cluster)
        session.flush()

        if project_configs:
            for idx, cfg in enumerate(project_configs):
                proj_id = cfg["project_id"]
                if isinstance(proj_id, str):
                    proj_id = UUID(proj_id)
                cluster_project = BenchmarkClusterProject(
                    cluster_id=cluster.id,
                    project_id=proj_id,
                    role=cfg.get("role", "competitor"),
                    sort_order=cfg.get("sort_order", idx),
                )
                session.add(cluster_project)
            session.flush()

        return cluster

    @staticmethod
    def get_cluster_by_id(session: Session, cluster_id: UUID) -> BenchmarkCluster | None:
        return session.execute(
            select(BenchmarkCluster)
            .where(BenchmarkCluster.id == cluster_id)
            .options(
                selectinload(BenchmarkCluster.projects).joinedload(BenchmarkClusterProject.project),
                selectinload(BenchmarkCluster.page_matches),
            )
        ).scalar_one_or_none()

    @staticmethod
    def list_clusters(session: Session) -> Sequence[BenchmarkCluster]:
        return session.execute(
            select(BenchmarkCluster)
            .order_by(BenchmarkCluster.created_at.desc())
            .options(
                selectinload(BenchmarkCluster.projects).joinedload(BenchmarkClusterProject.project),
            )
        ).scalars().all()

    @staticmethod
    def delete_cluster(session: Session, cluster_id: UUID) -> bool:
        cluster = session.get(BenchmarkCluster, cluster_id)
        if not cluster:
            return False
        session.delete(cluster)
        return True

    @staticmethod
    def add_project(
        session: Session,
        *,
        cluster_id: UUID,
        project_id: UUID,
        role: str = "competitor",
        sort_order: int = 0,
    ) -> BenchmarkClusterProject:
        existing = session.execute(
            select(BenchmarkClusterProject).where(
                BenchmarkClusterProject.cluster_id == cluster_id,
                BenchmarkClusterProject.project_id == project_id,
            )
        ).scalar_one_or_none()
        if existing:
            existing.role = role
            existing.sort_order = sort_order
            return existing

        item = BenchmarkClusterProject(
            cluster_id=cluster_id,
            project_id=project_id,
            role=role,
            sort_order=sort_order,
        )
        session.add(item)
        session.flush()
        session.expire_all()
        return item

    @staticmethod
    def remove_project(session: Session, cluster_id: UUID, project_id: UUID) -> bool:
        res: Any = session.execute(
            delete(BenchmarkClusterProject).where(
                BenchmarkClusterProject.cluster_id == cluster_id,
                BenchmarkClusterProject.project_id == project_id,
            )
        )
        session.flush()
        session.expire_all()
        return bool(res.rowcount and res.rowcount > 0)

    @staticmethod
    def save_page_match(
        session: Session,
        *,
        cluster_id: UUID,
        primary_page_id: UUID,
        competitor_page_id: UUID,
        match_type: str = "manual",
        notes: str | None = None,
    ) -> BenchmarkPageMatch:
        existing = session.execute(
            select(BenchmarkPageMatch).where(
                BenchmarkPageMatch.cluster_id == cluster_id,
                BenchmarkPageMatch.primary_page_id == primary_page_id,
                BenchmarkPageMatch.competitor_page_id == competitor_page_id,
            )
        ).scalar_one_or_none()

        if existing:
            existing.match_type = match_type
            existing.notes = notes
            return existing

        match = BenchmarkPageMatch(
            cluster_id=cluster_id,
            primary_page_id=primary_page_id,
            competitor_page_id=competitor_page_id,
            match_type=match_type,
            notes=notes,
        )
        session.add(match)
        session.flush()
        return match

    @staticmethod
    def delete_page_match(session: Session, cluster_id: UUID, match_id: UUID) -> bool:
        res: Any = session.execute(
            delete(BenchmarkPageMatch).where(
                BenchmarkPageMatch.cluster_id == cluster_id,
                BenchmarkPageMatch.id == match_id,
            )
        )
        return bool(res.rowcount and res.rowcount > 0)

    @staticmethod
    def get_cluster_comparative_analytics(session: Session, cluster_id: UUID) -> dict[str, Any]:
        """Calculates multi-university leaderboard, 6D radar overlay, category benchmarks, and page duels."""
        cluster = session.execute(
            select(BenchmarkCluster)
            .where(BenchmarkCluster.id == cluster_id)
            .options(
                selectinload(BenchmarkCluster.projects).joinedload(BenchmarkClusterProject.project),
                selectinload(BenchmarkCluster.page_matches).joinedload(BenchmarkPageMatch.primary_page),
                selectinload(BenchmarkCluster.page_matches).joinedload(BenchmarkPageMatch.competitor_page),
            )
        ).scalar_one_or_none()

        if not cluster:
            return {}

        project_items = cluster.projects
        leaderboard: list[dict[str, Any]] = []
        project_scores: dict[UUID, dict[str, Any]] = {}

        for cp in project_items:
            project = cp.project
            p_id = project.id

            # Get latest project content evaluation run
            latest_run = session.execute(
                select(ProjectContentEvaluationRun)
                .where(ProjectContentEvaluationRun.project_id == p_id)
                .order_by(ProjectContentEvaluationRun.finished_at.desc().nullslast())
                .limit(1)
            ).scalar_one_or_none()

            # Count URLs
            total_pages = session.execute(
                select(func.count(URL.id)).where(URL.project_id == p_id)
            ).scalar_one() or 0

            overall_score = float(latest_run.final_score) if (latest_run and latest_run.final_score is not None) else 0.0

            # 6D Criteria scores
            criteria_rows = session.execute(
                select(
                    LLMCriterion.code,
                    LLMCriterion.name,
                    func.avg(LLMStepResult.score / LLMStepResult.score_max * 100).label("avg_pct"),
                )
                .join(LLMStepRun, LLMStepRun.criterion_id == LLMCriterion.id)
                .join(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
                .where(LLMStepRun.project_id == p_id)
                .where(LLMStepResult.score.is_not(None))
                .where(LLMStepResult.score_max > 0)
                .group_by(LLMCriterion.code, LLMCriterion.name, LLMCriterion.sort_order)
                .order_by(LLMCriterion.sort_order)
            ).all()

            criteria_map = {
                code: round(float(avg_pct), 1) for code, name, avg_pct in criteria_rows if avg_pct is not None
            }

            # Content type / Category scores
            cat_rows = session.execute(
                select(
                    LLMContentType.code,
                    LLMContentType.name,
                    func.avg(PageContentEvaluationRun.final_score).label("avg_cat_score"),
                    func.count(PageContentEvaluationRun.id).label("page_count"),
                )
                .join(LLMPageEvaluationRun, LLMPageEvaluationRun.id == PageContentEvaluationRun.html_evaluation_run_id)
                .join(LLMContentType, LLMContentType.id == LLMPageEvaluationRun.content_type_id)
                .where(PageContentEvaluationRun.project_id == p_id)
                .where(PageContentEvaluationRun.final_score.is_not(None))
                .group_by(LLMContentType.code, LLMContentType.name)
            ).all()

            cat_map = {
                code: {"name": name or code, "score": round(float(avg_score), 1), "count": count}
                for code, name, avg_score, count in cat_rows if avg_score is not None
            }

            # Get latest pipeline run for active status
            latest_pipeline_run = session.execute(
                select(PipelineRun)
                .where(PipelineRun.project_id == p_id)
                .order_by(PipelineRun.created_at.desc())
                .limit(1)
            ).scalar_one_or_none()

            status_str = "not_analyzed"
            if latest_pipeline_run:
                if latest_pipeline_run.status in ("queued", "running"):
                    status_str = "running"
                elif latest_pipeline_run.status == "completed" or latest_run is not None:
                    status_str = "completed"
                elif latest_pipeline_run.status == "failed":
                    status_str = "failed"
            elif latest_run is not None:
                status_str = "completed"

            p_data: dict[str, Any] = {
                "project_id": str(p_id),
                "name": project.name,
                "domain": project.domain,
                "website_url": project.website_url,
                "role": cp.role,
                "sort_order": cp.sort_order,
                "overall_score": round(overall_score, 1),
                "star_rating": round((overall_score / 20.0), 1) if overall_score > 0 else 0.0,
                "total_pages": total_pages,
                "status": status_str,
                "latest_pipeline_run_id": str(latest_pipeline_run.id) if latest_pipeline_run else None,
                "latest_stage": latest_pipeline_run.current_stage if latest_pipeline_run else None,
                "error_message": latest_pipeline_run.error_message if (latest_pipeline_run and latest_pipeline_run.status == "failed") else None,
                "criteria": criteria_map,
                "categories": cat_map,
            }
            leaderboard.append(p_data)
            project_scores[p_id] = p_data

        # Sort leaderboard by overall score descending
        leaderboard.sort(key=lambda x: float(x.get("overall_score", 0.0)), reverse=True)

        # 6D Radar overlay definitions
        standard_criteria = [
            {"code": "direct_information_coverage", "name": "Direct Information Coverage"},
            {"code": "unique_reference_content", "name": "Unique Reference Content"},
            {"code": "logical_correctness", "name": "Logical Correctness"},
            {"code": "contextual_integrity", "name": "Contextual Integrity"},
            {"code": "authority_signal", "name": "Authority Signal"},
            {"code": "citation_capability", "name": "Citation Capability"},
        ]

        radar_overlay: list[dict[str, Any]] = []
        for crit in standard_criteria:
            entry: dict[str, Any] = {
                "criterion_code": crit["code"],
                "criterion_name": crit["name"],
                "scores": {},
            }
            for p_id, p_info in project_scores.items():
                entry["scores"][str(p_id)] = p_info["criteria"].get(crit["code"], 0.0)
            radar_overlay.append(entry)

        # Category comparison breakdown
        common_categories = [
            {"code": "program_description", "name": "Studiengangsbeschreibung"},
            {"code": "admissions", "name": "Bewerbung & Zulassung"},
            {"code": "faq", "name": "FAQ & Fragen"},
            {"code": "contact", "name": "Kontakt & Beratung"},
            {"code": "campus", "name": "Campus & Leben"},
        ]

        category_benchmarks: list[dict[str, Any]] = []
        for cat in common_categories:
            cat_entry: dict[str, Any] = {
                "category_code": cat["code"],
                "category_name": cat["name"],
                "project_scores": {},
            }
            for p_id, p_info in project_scores.items():
                cat_data = p_info["categories"].get(cat["code"])
                cat_entry["project_scores"][str(p_id)] = {
                    "score": cat_data["score"] if cat_data else 0.0,
                    "count": cat_data["count"] if cat_data else 0,
                }
            category_benchmarks.append(cat_entry)

        # Page Duels (1-to-1 Matched Core Pages)
        primary_item = next((cp for cp in project_items if cp.role == "primary"), project_items[0] if project_items else None)
        competitor_items = [cp for cp in project_items if cp != primary_item]

        page_duels: list[dict[str, Any]] = []

        if primary_item:
            primary_proj = primary_item.project

            # 1. Fetch saved manual/explicit matches
            for match in cluster.page_matches:
                p_url = match.primary_page
                c_url = match.competitor_page
                if not p_url or not c_url:
                    continue

                p_eval = session.execute(
                    select(PageContentEvaluationRun).where(PageContentEvaluationRun.url_id == p_url.id).limit(1)
                ).scalar_one_or_none()
                c_eval = session.execute(
                    select(PageContentEvaluationRun).where(PageContentEvaluationRun.url_id == c_url.id).limit(1)
                ).scalar_one_or_none()

                p_path = urlparse(p_url.url).path or p_url.url
                c_path = urlparse(c_url.url).path or c_url.url

                duel = {
                    "match_id": str(match.id),
                    "match_type": match.match_type,
                    "primary_page": {
                        "id": str(p_url.id),
                        "url": p_url.url,
                        "title": p_path,
                        "score": round(float(p_eval.final_score), 1) if p_eval and p_eval.final_score is not None else 0.0,
                    },
                    "competitor_page": {
                        "id": str(c_url.id),
                        "project_id": str(c_url.project_id),
                        "url": c_url.url,
                        "title": c_path,
                        "score": round(float(c_eval.final_score), 1) if c_eval and c_eval.final_score is not None else 0.0,
                    },
                    "notes": match.notes,
                    "winner": "primary" if (p_eval and c_eval and (p_eval.final_score or 0) >= (c_eval.final_score or 0)) else "competitor",
                }
                page_duels.append(duel)

            # 2. Auto-match core pages if no explicit matches exist
            if not page_duels and competitor_items:
                primary_pages = session.execute(
                    select(URL, PageContentEvaluationRun)
                    .join(PageContentEvaluationRun, PageContentEvaluationRun.url_id == URL.id)
                    .where(URL.project_id == primary_proj.id)
                    .limit(6)
                ).all()

                for comp_cp in competitor_items:
                    comp_proj = comp_cp.project
                    comp_pages = session.execute(
                        select(URL, PageContentEvaluationRun)
                        .join(PageContentEvaluationRun, PageContentEvaluationRun.url_id == URL.id)
                        .where(URL.project_id == comp_proj.id)
                        .limit(6)
                    ).all()

                    for idx, (p_url, p_eval) in enumerate(primary_pages):
                        if idx < len(comp_pages):
                            c_u, c_e = comp_pages[idx]
                            p_score = round(float(p_eval.final_score), 1) if p_eval.final_score is not None else 0.0
                            c_score = round(float(c_e.final_score), 1) if c_e.final_score is not None else 0.0
                            page_duels.append({
                                "match_id": f"auto-{p_url.id}-{c_u.id}",
                                "match_type": "auto_content_type",
                                "primary_page": {
                                    "id": str(p_url.id),
                                    "url": p_url.url,
                                    "title": urlparse(p_url.url).path or p_url.url,
                                    "score": p_score,
                                },
                                "competitor_page": {
                                    "id": str(c_u.id),
                                    "project_id": str(comp_proj.id),
                                    "url": c_u.url,
                                    "title": urlparse(c_u.url).path or c_u.url,
                                    "score": c_score,
                                },
                                "winner": "primary" if p_score >= c_score else "competitor",
                                "notes": "Automatically paired by canonical content type and structure.",
                            })

        return {
            "cluster_id": str(cluster.id),
            "name": cluster.name,
            "description": cluster.description,
            "preset_key": cluster.preset_key,
            "leaderboard": leaderboard,
            "radar_overlay": radar_overlay,
            "category_benchmarks": category_benchmarks,
            "page_duels": page_duels,
        }
