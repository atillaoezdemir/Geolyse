from __future__ import annotations

import os
from collections import defaultdict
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
        discipline: str = "informatik",
        project_configs: list[dict[str, Any]] | None = None,
    ) -> BenchmarkCluster:
        cluster = BenchmarkCluster(
            name=name,
            description=description,
            preset_key=preset_key,
            discipline=discipline,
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
                    website_url=cfg.get("website_url"),
                    sitemap_url=cfg.get("sitemap_url"),
                    allowed_hosts=cfg.get("allowed_hosts") or [],
                    include_path_prefixes=cfg.get("include_path_prefixes") or [],
                    exclude_path_prefixes=cfg.get("exclude_path_prefixes") or [],
                    max_urls=cfg.get("max_urls"),
                    max_depth=cfg.get("max_depth"),
                    max_pdfs=cfg.get("max_pdfs"),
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
    def update_cluster(
        session: Session,
        cluster_id: UUID,
        *,
        name: str | None = None,
        description: str | None = None,
        description_is_set: bool = False,
        discipline: str | None = None,
    ) -> BenchmarkCluster | None:
        cluster = BenchmarkClusterRepository.get_cluster_by_id(session, cluster_id)
        if not cluster:
            return None
        if name is not None:
            cluster.name = name
        if description_is_set:
            cluster.description = description
        if discipline is not None:
            cluster.discipline = discipline
        session.flush()
        return cluster

    @staticmethod
    def add_project(
        session: Session,
        *,
        cluster_id: UUID,
        project_id: UUID,
        role: str = "competitor",
        sort_order: int = 0,
        scope_config: dict[str, Any] | None = None,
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
            if scope_config:
                for key, value in scope_config.items():
                    setattr(existing, key, value)
            return existing

        item = BenchmarkClusterProject(
            cluster_id=cluster_id,
            project_id=project_id,
            role=role,
            sort_order=sort_order,
            **(scope_config or {}),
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

        if project_items:
            project_ids = [cp.project.id for cp in project_items]

            # 1. Batched latest project content evaluation run per project
            rn_eval = (
                select(
                    ProjectContentEvaluationRun.project_id,
                    ProjectContentEvaluationRun.final_score,
                    func.row_number().over(
                        partition_by=ProjectContentEvaluationRun.project_id,
                        order_by=(
                            ProjectContentEvaluationRun.finished_at.desc().nullslast(),
                            ProjectContentEvaluationRun.created_at.desc(),
                        ),
                    ).label("rn"),
                )
                .where(ProjectContentEvaluationRun.project_id.in_(project_ids))
                .subquery()
            )
            eval_rows = session.execute(
                select(rn_eval.c.project_id, rn_eval.c.final_score).where(rn_eval.c.rn == 1)
            ).all()
            latest_eval_by_proj: dict[UUID, float | None] = {row[0]: row[1] for row in eval_rows}

            # 2. Batched URL counts per project
            url_count_rows = session.execute(
                select(URL.project_id, func.count(URL.id))
                .where(URL.project_id.in_(project_ids))
                .group_by(URL.project_id)
            ).all()
            url_counts_by_proj: dict[UUID, int] = {row[0]: row[1] for row in url_count_rows}

            # 3. Batched 6D Criteria scores per project
            all_criteria_rows = session.execute(
                select(
                    LLMStepRun.project_id,
                    LLMCriterion.code,
                    LLMCriterion.name,
                    func.avg(LLMStepResult.score / LLMStepResult.score_max * 100).label("avg_pct"),
                )
                .join(LLMStepRun, LLMStepRun.criterion_id == LLMCriterion.id)
                .join(LLMStepResult, LLMStepResult.step_run_id == LLMStepRun.id)
                .where(LLMStepRun.project_id.in_(project_ids))
                .where(LLMStepResult.score.is_not(None))
                .where(LLMStepResult.score_max > 0)
                .group_by(LLMStepRun.project_id, LLMCriterion.code, LLMCriterion.name, LLMCriterion.sort_order)
                .order_by(LLMCriterion.sort_order)
            ).all()
            criteria_map_by_proj: dict[UUID, dict[str, float]] = defaultdict(dict)
            for proj_id, code, name, avg_pct in all_criteria_rows:
                if avg_pct is not None:
                    criteria_map_by_proj[proj_id][code] = round(float(avg_pct), 1)

            # 4. Batched Content type / Category scores per project
            all_cat_rows = session.execute(
                select(
                    PageContentEvaluationRun.project_id,
                    LLMContentType.code,
                    LLMContentType.name,
                    func.avg(PageContentEvaluationRun.final_score).label("avg_cat_score"),
                    func.count(PageContentEvaluationRun.id).label("page_count"),
                )
                .join(LLMPageEvaluationRun, LLMPageEvaluationRun.id == PageContentEvaluationRun.html_evaluation_run_id)
                .join(LLMContentType, LLMContentType.id == LLMPageEvaluationRun.content_type_id)
                .where(PageContentEvaluationRun.project_id.in_(project_ids))
                .where(PageContentEvaluationRun.final_score.is_not(None))
                .group_by(PageContentEvaluationRun.project_id, LLMContentType.code, LLMContentType.name)
            ).all()
            cat_map_by_proj: dict[UUID, dict[str, dict[str, Any]]] = defaultdict(dict)
            for proj_id, code, name, avg_score, count in all_cat_rows:
                if avg_score is not None:
                    cat_map_by_proj[proj_id][code] = {
                        "name": name or code,
                        "score": round(float(avg_score), 1),
                        "count": count,
                    }

            # 5. Batched latest pipeline run per project
            rn_pipeline = (
                select(
                    PipelineRun.id,
                    PipelineRun.project_id,
                    PipelineRun.status,
                    PipelineRun.current_stage,
                    PipelineRun.error_message,
                    func.row_number().over(
                        partition_by=PipelineRun.project_id,
                        order_by=PipelineRun.created_at.desc(),
                    ).label("rn"),
                )
                .where(PipelineRun.project_id.in_(project_ids))
                .subquery()
            )
            pipeline_rows = session.execute(
                select(
                    rn_pipeline.c.project_id,
                    rn_pipeline.c.id,
                    rn_pipeline.c.status,
                    rn_pipeline.c.current_stage,
                    rn_pipeline.c.error_message,
                ).where(rn_pipeline.c.rn == 1)
            ).all()
            latest_pipeline_by_proj = {
                row[0]: {
                    "id": row[1],
                    "status": row[2],
                    "current_stage": row[3],
                    "error_message": row[4],
                }
                for row in pipeline_rows
            }

            # 6. Batched costs and tokens
            pipeline_cost_rows = session.execute(
                select(PipelineRun.project_id, func.sum(PipelineRun.estimated_cost))
                .where(PipelineRun.project_id.in_(project_ids))
                .where(PipelineRun.estimated_cost.is_not(None))
                .group_by(PipelineRun.project_id)
            ).all()
            pipeline_costs_by_proj: dict[UUID, float] = {
                row[0]: row[1] for row in pipeline_cost_rows if row[1] is not None
            }

            pce_cost_rows = session.execute(
                select(ProjectContentEvaluationRun.project_id, func.sum(ProjectContentEvaluationRun.estimated_cost))
                .where(ProjectContentEvaluationRun.project_id.in_(project_ids))
                .where(ProjectContentEvaluationRun.estimated_cost.is_not(None))
                .group_by(ProjectContentEvaluationRun.project_id)
            ).all()
            pce_costs_by_proj: dict[UUID, float] = {
                row[0]: row[1] for row in pce_cost_rows if row[1] is not None
            }

            pce_token_rows = session.execute(
                select(
                    ProjectContentEvaluationRun.project_id,
                    func.sum(ProjectContentEvaluationRun.input_tokens),
                    func.sum(ProjectContentEvaluationRun.output_tokens),
                )
                .where(ProjectContentEvaluationRun.project_id.in_(project_ids))
                .group_by(ProjectContentEvaluationRun.project_id)
            ).all()
            pce_tokens_by_proj: dict[UUID, tuple[int, int]] = {
                row[0]: (row[1] or 0, row[2] or 0) for row in pce_token_rows
            }

            page_token_rows = session.execute(
                select(
                    PageContentEvaluationRun.project_id,
                    func.sum(PageContentEvaluationRun.input_tokens),
                    func.sum(PageContentEvaluationRun.output_tokens),
                )
                .where(PageContentEvaluationRun.project_id.in_(project_ids))
                .group_by(PageContentEvaluationRun.project_id)
            ).all()
            page_tokens_by_proj: dict[UUID, tuple[int, int]] = {
                row[0]: (row[1] or 0, row[2] or 0) for row in page_token_rows
            }

            for cp in project_items:
                project = cp.project
                p_id = project.id

                has_eval_run = p_id in latest_eval_by_proj
                eval_score = latest_eval_by_proj.get(p_id)
                overall_score = float(eval_score) if (has_eval_run and eval_score is not None) else 0.0

                total_pages = url_counts_by_proj.get(p_id, 0)
                criteria_map = criteria_map_by_proj.get(p_id, {})
                cat_map = cat_map_by_proj.get(p_id, {})

                pipe_info = latest_pipeline_by_proj.get(p_id)
                status_str = "not_analyzed"
                pipe_status: str | None = None
                if pipe_info:
                    raw_status = pipe_info["status"]
                    pipe_status = (raw_status.value if hasattr(raw_status, "value") else str(raw_status)).lower()
                    if pipe_status in ("queued", "running", "pending_submission", "cancelling"):
                        status_str = "running"
                    elif pipe_status in ("completed", "succeeded") or has_eval_run:
                        status_str = "completed"
                    elif pipe_status in ("failed", "cancelled"):
                        status_str = "failed"
                elif has_eval_run:
                    status_str = "completed"

                cost_val = pipeline_costs_by_proj.get(p_id)
                if cost_val is None:
                    cost_val = pce_costs_by_proj.get(p_id)
                if cost_val is not None:
                    bm_project_cost = round(float(cost_val), 2)
                else:
                    pce_tokens = pce_tokens_by_proj.get(p_id)
                    page_tokens = page_tokens_by_proj.get(p_id)
                    inp = (pce_tokens[0] if pce_tokens else 0) + (page_tokens[0] if page_tokens else 0)
                    out = (pce_tokens[1] if pce_tokens else 0) + (page_tokens[1] if page_tokens else 0)
                    if inp > 0 or out > 0:
                        inp_rate = float(os.getenv("GEMINI_INPUT_USD_PER_MILLION_TOKENS", "0.25"))
                        out_rate = float(os.getenv("GEMINI_OUTPUT_USD_PER_MILLION_TOKENS", "1.50"))
                        bm_project_cost = round((inp * inp_rate + out * out_rate) / 1_000_000, 2)
                    else:
                        bm_project_cost = 0.0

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
                    "latest_pipeline_run_id": str(pipe_info["id"]) if pipe_info else None,
                    "latest_stage": pipe_info["current_stage"] if pipe_info else None,
                    "error_message": pipe_info["error_message"] if (pipe_info and pipe_status == "failed") else None,
                    "criteria": criteria_map,
                    "categories": cat_map,
                    "estimated_cost": bm_project_cost,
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
                # A missing criterion means the project has not been evaluated
                # for it yet. It must not be represented as a real 0 score.
                entry["scores"][str(p_id)] = p_info["criteria"].get(crit["code"])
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
                    # Keep an actual zero score distinct from a category that
                    # has no evaluated pages at all.
                    "score": cat_data["score"] if cat_data else None,
                    "count": cat_data["count"] if cat_data else 0,
                }
            category_benchmarks.append(cat_entry)

        # Page Duels (1-to-1 Matched Core Pages)
        primary_item = next((cp for cp in project_items if cp.role == "primary"), project_items[0] if project_items else None)
        competitor_items = [cp for cp in project_items if cp != primary_item]

        page_duels: list[dict[str, Any]] = []

        if primary_item:
            primary_proj = primary_item.project
            competitor_names = {str(item.project.id): item.project.name for item in competitor_items}
            matched_competitor_ids: set[str] = set()

            # 1. Fetch saved manual/explicit matches
            matched_url_ids: set[UUID] = set()
            for match in cluster.page_matches:
                if match.primary_page:
                    matched_url_ids.add(match.primary_page.id)
                if match.competitor_page:
                    matched_url_ids.add(match.competitor_page.id)

            eval_by_url_id: dict[UUID, PageContentEvaluationRun] = {}
            if matched_url_ids:
                eval_rows_duels = session.execute(
                    select(PageContentEvaluationRun)
                    .where(PageContentEvaluationRun.url_id.in_(matched_url_ids))
                ).scalars().all()
                for ev in eval_rows_duels:
                    if ev.url_id not in eval_by_url_id:
                        eval_by_url_id[ev.url_id] = ev

            for match in cluster.page_matches:
                p_url = match.primary_page
                c_url = match.competitor_page
                if not p_url or not c_url:
                    continue

                p_eval = eval_by_url_id.get(p_url.id)
                c_eval = eval_by_url_id.get(c_url.id)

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
                    "competitor_name": competitor_names.get(str(c_url.project_id), c_url.project_id),
                    "notes": match.notes,
                    "winner": "primary" if (p_eval and c_eval and (p_eval.final_score or 0) >= (c_eval.final_score or 0)) else "competitor",
                }
                page_duels.append(duel)
                matched_competitor_ids.add(str(c_url.project_id))

            # 2. Keep manual matches, then fill every competitor without one with automatic pairs.
            if competitor_items:
                primary_pages = session.execute(
                    select(URL.id, URL.url, PageContentEvaluationRun.final_score)
                    .join(PageContentEvaluationRun, PageContentEvaluationRun.url_id == URL.id)
                    .where(URL.project_id == primary_proj.id)
                    .limit(6)
                ).all()

                unmatched_comp_ids = [
                    comp_cp.project.id
                    for comp_cp in competitor_items
                    if str(comp_cp.project.id) not in matched_competitor_ids
                ]

                comp_pages_by_proj: dict[UUID, list[tuple[UUID, str, float | None]]] = defaultdict(list)
                if unmatched_comp_ids:
                    rn_pages = (
                        select(
                            URL.id.label("url_id"),
                            URL.project_id,
                            URL.url,
                            PageContentEvaluationRun.final_score,
                            func.row_number().over(
                                partition_by=URL.project_id,
                                order_by=URL.id,
                            ).label("rn"),
                        )
                        .join(PageContentEvaluationRun, PageContentEvaluationRun.url_id == URL.id)
                        .where(URL.project_id.in_(unmatched_comp_ids))
                        .subquery()
                    )
                    comp_page_rows = session.execute(
                        select(
                            rn_pages.c.project_id,
                            rn_pages.c.url_id,
                            rn_pages.c.url,
                            rn_pages.c.final_score,
                        ).where(rn_pages.c.rn <= 6)
                    ).all()
                    for proj_id, url_id, url_str, final_score in comp_page_rows:
                        comp_pages_by_proj[proj_id].append((url_id, url_str, final_score))

                for comp_cp in competitor_items:
                    comp_proj = comp_cp.project
                    if str(comp_proj.id) in matched_competitor_ids:
                        continue
                    comp_pages = comp_pages_by_proj.get(comp_proj.id, [])

                    for idx, (p_url_id, p_url_str, p_final_score) in enumerate(primary_pages):
                        if idx < len(comp_pages):
                            c_u_id, c_u_str, c_final_score = comp_pages[idx]
                            p_score = round(float(p_final_score), 1) if p_final_score is not None else 0.0
                            c_score = round(float(c_final_score), 1) if c_final_score is not None else 0.0
                            page_duels.append({
                                "match_id": f"auto-{p_url_id}-{c_u_id}",
                                "match_type": "auto_content_type",
                                "primary_page": {
                                    "id": str(p_url_id),
                                    "url": p_url_str,
                                    "title": urlparse(p_url_str).path or p_url_str,
                                    "score": p_score,
                                },
                                "competitor_page": {
                                    "id": str(c_u_id),
                                    "project_id": str(comp_proj.id),
                                    "url": c_u_str,
                                    "title": urlparse(c_u_str).path or c_u_str,
                                    "score": c_score,
                                },
                                "competitor_name": comp_proj.name,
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
