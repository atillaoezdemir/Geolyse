from __future__ import annotations

from uuid import UUID

from infra.db.session import get_session
from packages.core.db.repositories.AuthRepository import AuthRepository
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.email import EmailService, get_email_service, pipeline_email_notifications_enabled
from packages.core.email_templates import (
    CompletionEmailContext,
    CompletionEmailMetric,
    render_pipeline_completion_email,
)
from packages.core.logging import get_logger
from packages.core.pipeline_runs import sanitized_pipeline_exception_type

logger = get_logger(__name__)


def deliver_pipeline_completion_notification(
    pipeline_run_id: UUID,
    *,
    email_service: EmailService | None = None,
) -> bool:
    """Best-effort delivery that never changes the completed pipeline state."""
    if not pipeline_email_notifications_enabled():
        return False

    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, pipeline_run_id, for_update=True)
        if pipeline_run is None or not PipelineRunRepository.claim_completion_notification(
            session, pipeline_run
        ):
            return False

        admin_user = (
            AuthRepository.find_admin_by_id(session, pipeline_run.triggered_by_user_id)
            if pipeline_run.triggered_by_user_id is not None
            else None
        )
        recipient = admin_user.email if admin_user is not None else None
        if not recipient:
            PipelineRunRepository.mark_completion_notification_skipped(session, pipeline_run)
            logger.warning(
                "pipeline_completion_notification_skipped_missing_email",
                extra={"pipeline_run_id": str(pipeline_run.id)},
            )
            return False

        project = pipeline_run.project
        payload = CompletionEmailContext(
            recipient=recipient,
            project_name=project.name if project is not None else "Unbekanntes Projekt",
            domain=project.domain if project is not None else None,
            started_at=pipeline_run.started_at,
            completed_at=pipeline_run.completed_at,
            metrics=_completion_metrics(
                urls_processed=pipeline_run.urls_processed,
                pdfs_parsed=pipeline_run.pdfs_parsed,
                urls_discovered=pipeline_run.urls_discovered,
                pages_sent_to_llm=pipeline_run.pages_sent_to_llm,
            ),
            completed_stage_count=sum(
                1 for stage in pipeline_run.stages if stage.status.value == "SUCCEEDED"
            )
            or None,
        )

    message = render_pipeline_completion_email(payload)
    try:
        (email_service or get_email_service()).send(message)
    except Exception as exc:
        logger.exception(
            "pipeline_completion_notification_failed",
            extra={
                "pipeline_run_id": str(pipeline_run_id),
                "error_type": sanitized_pipeline_exception_type(exc),
            },
        )
        with get_session() as session:
            pipeline_run = PipelineRunRepository.find_by_id(session, pipeline_run_id, for_update=True)
            if pipeline_run is not None:
                PipelineRunRepository.record_completion_notification_failure(
                    session, pipeline_run, str(exc)
                )
        return False

    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, pipeline_run_id, for_update=True)
        if pipeline_run is not None:
            PipelineRunRepository.mark_completion_notification_sent(session, pipeline_run)
    logger.info("pipeline_completion_notification_sent", extra={"pipeline_run_id": str(pipeline_run_id)})
    return True


def deliver_pending_completion_notifications(*, limit: int = 100) -> int:
    if not pipeline_email_notifications_enabled():
        return 0
    with get_session() as session:
        pipeline_run_ids = PipelineRunRepository.find_completion_notification_candidates(
            session, limit=limit
        )
    return sum(deliver_pipeline_completion_notification(run_id) for run_id in pipeline_run_ids)


def _completion_metrics(
    *,
    urls_processed: int,
    pdfs_parsed: int,
    urls_discovered: int,
    pages_sent_to_llm: int,
) -> tuple[CompletionEmailMetric, ...]:
    metrics: list[CompletionEmailMetric] = []
    if urls_processed > 0:
        metrics.append(CompletionEmailMetric("Webseiten analysiert", urls_processed))
    if pdfs_parsed > 0:
        metrics.append(CompletionEmailMetric("PDF-Dokumente verarbeitet", pdfs_parsed))
    if urls_discovered > 0:
        metrics.append(CompletionEmailMetric("URLs erkannt", urls_discovered))
    if pages_sent_to_llm > 0:
        metrics.append(CompletionEmailMetric("Seiten bewertet", pages_sent_to_llm))
    return tuple(metrics[:3])
