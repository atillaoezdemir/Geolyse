from __future__ import annotations

import hashlib

from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.RecommendationTask import RecommendationPriority, RecommendationTask


def recommendation_fingerprint(description: str) -> str:
    normalized = " ".join(description.casefold().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def infer_recommendation_priority(description: str, reason: str | None = None) -> RecommendationPriority:
    text = f"{description} {reason or ''}".lower()
    high_signals = [
        "schema", "json-ld", "structured data", "deadline", "admission", "bewerbung",
        "frist", "voraussetzung", "h1", "contact", "missing", "unclear", "critical",
        "faq", "direct answer", "no clear answer",
    ]
    if any(k in text for k in high_signals):
        return RecommendationPriority.HIGH

    low_signals = [
        "minor", "styling", "spacing", "consider", "optional", "wording", "aesthetic",
        "typography", "secondary",
    ]
    if any(k in text for k in low_signals):
        return RecommendationPriority.LOW

    return RecommendationPriority.MEDIUM


def sync_evaluation_recommendations(
    session: Session,
    evaluation: LLMPageEvaluationRun,
) -> list[RecommendationTask]:
    existing = list(
        session.scalars(
            select(RecommendationTask).where(
                RecommendationTask.project_id == evaluation.project_id,
                RecommendationTask.url_id == evaluation.url_id,
            )
        ).all()
    )
    by_fingerprint = {task.source_fingerprint: task for task in existing}
    current_fingerprints: set[str] = set()
    synced: list[RecommendationTask] = []

    for index, raw_description in enumerate(evaluation.recommendations or []):
        description = raw_description.strip()
        if not description:
            continue
        fingerprint = recommendation_fingerprint(description)
        if fingerprint in current_fingerprints:
            continue
        current_fingerprints.add(fingerprint)
        reason = evaluation.gaps[index].strip() if index < len(evaluation.gaps or []) else None
        inferred_priority = infer_recommendation_priority(description, reason)

        task = by_fingerprint.get(fingerprint)
        if task is None:
            task = RecommendationTask(
                project_id=evaluation.project_id,
                url_id=evaluation.url_id,
                evaluation_run_id=evaluation.id,
                source_fingerprint=fingerprint,
                description=description,
                reason=reason or None,
                priority=inferred_priority,
            )
            session.add(task)
        else:
            task.evaluation_run_id = evaluation.id
            task.description = description
            task.reason = reason or task.reason
            # Only upgrade priority if not explicitly changed by user
            if task.priority == RecommendationPriority.MEDIUM and inferred_priority != RecommendationPriority.MEDIUM:
                task.priority = inferred_priority
            task.is_current = True
        synced.append(task)

    for task in existing:
        if task.source_fingerprint not in current_fingerprints:
            task.is_current = False

    session.flush()
    return synced
