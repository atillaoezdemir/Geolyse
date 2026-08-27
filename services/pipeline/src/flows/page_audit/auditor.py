from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.core.db.models.PageAuditRun import PageAuditRun, PageAuditRunStatus
from packages.core.db.models.PageSignal import PageSignal, PageSignalStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.PageAuditRunRepository import PageAuditRunRepository
from packages.core.db.repositories.URLContentSnapshotRepository import URLContentSnapshotRepository

from .context import ProjectAuditContext
from .detectors import DETECTORS, Detector
from .language import detect_language
from .page_document import PageDocument
from .signals import AUDIT_VERSION, SignalDraft, signal_fingerprint


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PageAuditSummary:
    audit_run_id: UUID
    url_id: UUID
    status: str
    signal_count: int
    missing_count: int


@dataclass(frozen=True)
class AuditCandidate:
    url: URL
    snapshot: URLContentSnapshot


def audit_project_pages(
    session: Session,
    project_id: UUID,
    *,
    limit: int | None = None,
    force: bool = False,
    url_ids: list[UUID] | None = None,
    pipeline_run_id: UUID | None = None,
    detectors: tuple[Detector, ...] = DETECTORS,
) -> list[PageAuditSummary]:
    """Audit every crawled page of a project whose content has not been audited yet.

    Reading and parsing the stored HTML of a whole project is the expensive part, so it only
    happens once at least one page actually needs auditing: audits are keyed by content
    snapshot, and an unchanged page keeps the audit it already has.
    """
    if url_ids == []:
        return []

    urls = _load_project_urls(session=session, project_id=project_id)
    if not urls:
        return []

    latest_snapshot_ids = URLContentSnapshotRepository.find_latest_ids_by_url_ids(
        session=session,
        url_ids=[url.id for url in urls],
    )
    pending_urls = _select_pending_urls(
        session=session,
        urls=urls,
        latest_snapshot_ids=latest_snapshot_ids,
        url_ids=url_ids,
        force=force,
    )
    if limit is not None:
        pending_urls = pending_urls[:limit]
    if not pending_urls:
        logger.info(
            "page_audit_skipped_unchanged",
            extra={"project_id": str(project_id), "candidate_count": len(latest_snapshot_ids)},
        )
        return []

    if force:
        PageAuditRunRepository.delete_for_snapshots(
            session,
            snapshot_ids=[latest_snapshot_ids[url.id] for url in pending_urls],
            audit_version=AUDIT_VERSION,
        )

    # Cross-page checks such as hreflang reciprocity compare a page with every other page of
    # the project, so the context is always built from the full crawl, not from the subset
    # being audited.
    snapshots = URLContentSnapshotRepository.find_by_ids(
        session=session,
        snapshot_ids=list(latest_snapshot_ids.values()),
    )
    # A snapshot without stored HTML cannot be audited, and including it would report every
    # check as missing for a page nobody has actually seen.
    documents = {
        url.id: PageDocument.from_html(url=url.url, html=snapshot.raw_html)
        for url in urls
        if (snapshot_id := latest_snapshot_ids.get(url.id)) is not None
        and (snapshot := snapshots.get(snapshot_id)) is not None
        and snapshot.raw_html
    }
    context = ProjectAuditContext.from_documents(list(documents.values()))

    summaries = [
        _audit_page(
            session=session,
            candidate=AuditCandidate(url=url, snapshot=snapshots[latest_snapshot_ids[url.id]]),
            document=documents[url.id],
            context=context,
            detectors=detectors,
            pipeline_run_id=pipeline_run_id,
        )
        for url in pending_urls
        if url.id in documents
    ]

    logger.info(
        "page_audit_completed",
        extra={
            "project_id": str(project_id),
            "audited_page_count": len(summaries),
            "candidate_count": len(latest_snapshot_ids),
            "audit_version": AUDIT_VERSION,
        },
    )
    return summaries


def _audit_page(
    session: Session,
    *,
    candidate: AuditCandidate,
    document: PageDocument,
    context: ProjectAuditContext,
    detectors: tuple[Detector, ...],
    pipeline_run_id: UUID | None,
) -> PageAuditSummary:
    started_at = datetime.now()
    guess = detect_language(document.text)
    audit_run = PageAuditRun(
        url_id=candidate.url.id,
        url_content_snapshot_id=candidate.snapshot.id,
        pipeline_run_id=pipeline_run_id,
        status=PageAuditRunStatus.COMPLETED,
        audit_version=AUDIT_VERSION,
        declared_language=document.declared_language,
        detected_language=guess.language,
        language_confidence=guess.confidence,
        started_at=started_at,
        completed_at=None,
        failure_summary=None,
    )
    session.add(audit_run)
    session.flush()

    drafts: list[SignalDraft] = []
    failures: list[str] = []
    for detector in detectors:
        try:
            detected = list(detector.detect(document, context))
        except Exception as exc:
            failures.append(f"{detector.name}: {type(exc).__name__}")
            logger.warning(
                "page_audit_detector_failed",
                extra={
                    "url_id": str(candidate.url.id),
                    "detector": detector.name,
                    "error_type": type(exc).__name__,
                    "error_message": str(exc)[:500],
                },
            )
            continue
        for draft in detected:
            drafts.append(draft)
            session.add(_to_signal(audit_run=audit_run, detector=detector, draft=draft))

    audit_run.completed_at = datetime.now()
    if failures:
        audit_run.status = PageAuditRunStatus.FAILED
        audit_run.failure_summary = "; ".join(failures)[:500]
    session.flush()

    return PageAuditSummary(
        audit_run_id=audit_run.id,
        url_id=candidate.url.id,
        status=audit_run.status.value,
        signal_count=len(drafts),
        missing_count=sum(1 for draft in drafts if draft.status is PageSignalStatus.MISSING),
    )


def _to_signal(
    *,
    audit_run: PageAuditRun,
    detector: Detector,
    draft: SignalDraft,
) -> PageSignal:
    return PageSignal(
        audit_run_id=audit_run.id,
        signal_key=draft.signal_key,
        instance_key=draft.instance_key,
        status=draft.status,
        detector=detector.name,
        detector_version=detector.version,
        source=draft.source,
        confidence=draft.confidence,
        evidence_type=draft.evidence_type,
        evidence_path=draft.evidence_path,
        evidence_excerpt=draft.evidence_excerpt,
        details=draft.details,
        fingerprint=signal_fingerprint(draft),
    )


def _load_project_urls(session: Session, *, project_id: UUID) -> list[URL]:
    stmt = (
        select(URL)
        .where(URL.project_id == project_id)
        .where(URL.status == URLStatus.DONE)
        .order_by(URL.url)
    )
    return list(session.scalars(stmt).all())


def _select_pending_urls(
    session: Session,
    *,
    urls: list[URL],
    latest_snapshot_ids: dict[UUID, UUID],
    url_ids: list[UUID] | None,
    force: bool,
) -> list[URL]:
    scope = set(url_ids) if url_ids is not None else None
    in_scope = [
        url
        for url in urls
        if url.id in latest_snapshot_ids and (scope is None or url.id in scope)
    ]
    if force:
        return in_scope

    audited = PageAuditRunRepository.find_audited_snapshot_ids(
        session,
        snapshot_ids=[latest_snapshot_ids[url.id] for url in in_scope],
        audit_version=AUDIT_VERSION,
    )
    return [url for url in in_scope if latest_snapshot_ids[url.id] not in audited]
