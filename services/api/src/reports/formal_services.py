from __future__ import annotations

import os
from datetime import datetime, timezone
from uuid import UUID, uuid4

from prefect.deployments import run_deployment

from infra.db.session import get_session
from packages.core.db.models.FormalReport import FormalReport, FormalReportLanguage, FormalReportStatus
from packages.core.db.repositories.FormalReportRepository import FormalReportRepository
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.pipeline_runs import PipelineRunStatus, sanitized_pipeline_exception_message, sanitized_pipeline_exception_type


class FormalReportNotFoundError(ValueError):
    pass


class FormalReportRequestError(ValueError):
    pass


class FormalReportTriggerError(RuntimeError):
    pass


def create_formal_report(
    *, project_id: UUID, source_pipeline_run_id: UUID, language: FormalReportLanguage
) -> FormalReport:
    with get_session() as session:
        if ProjectRepository.find_by_id(session, project_id) is None:
            raise FormalReportNotFoundError("Project not found")
        source = PipelineRunRepository.find_by_id(session, source_pipeline_run_id)
        if source is None or source.project_id != project_id:
            raise FormalReportNotFoundError("Source analysis run not found")
        if source.status != PipelineRunStatus.SUCCEEDED:
            raise FormalReportRequestError("The source analysis run must be completed")

        generation = PipelineRunRepository.create_queued(
            session=session,
            pipeline_name="formal-report",
            project_id=project_id,
            config_snapshot={
                "source_pipeline_run_id": str(source_pipeline_run_id),
                "language": language.value,
            },
        )
        # Persist the parent run before adding its immutable report artifact. The ORM has no
        # relationship between these two foreign-key columns to infer flush ordering from.
        session.flush()
        report_id = uuid4()
        report = FormalReport(
            id=report_id,
            project_id=project_id,
            source_pipeline_run_id=source_pipeline_run_id,
            generation_pipeline_run_id=generation.id,
            language=language,
            status=FormalReportStatus.QUEUED,
            document_number=_document_number(report_id),
            archive_version=FormalReportRepository.next_archive_version(session, project_id),
        )
        session.add(report)
        generation_id = generation.id

    try:
        prefect_run = run_deployment(
            name=os.getenv("FORMAL_REPORT_DEPLOYMENT_NAME", "formal-report-flow/formal-report"),
            parameters={"pipeline_run_id": str(generation_id), "formal_report_id": str(report_id)},
            timeout=0,
            as_subflow=False,
        )
        prefect_flow_run_id = str(_flow_run_id(prefect_run))
    except Exception as exc:
        with get_session() as session:
            stored_generation = PipelineRunRepository.find_by_id(session, generation_id)
            stored_report = FormalReportRepository.find_by_id(session, report_id)
            if stored_generation is not None:
                PipelineRunRepository.record_failure(
                    session, stored_generation, sanitized_pipeline_exception_type(exc), sanitized_pipeline_exception_message(exc)
                )
            if stored_report is not None:
                stored_report.status = FormalReportStatus.FAILED
                stored_report.error_message = sanitized_pipeline_exception_message(exc)
        raise FormalReportTriggerError("Could not trigger formal report generation") from exc

    with get_session() as session:
        stored_generation = PipelineRunRepository.find_by_id(session, generation_id)
        stored_report = FormalReportRepository.find_by_id(session, report_id)
        if stored_generation is None or stored_report is None:
            raise RuntimeError("Formal report was not persisted")
        PipelineRunRepository.attach_prefect_flow_run_id(session, stored_generation, prefect_flow_run_id)
        session.flush()
        return stored_report


def list_formal_reports(project_id: UUID) -> list[FormalReport]:
    with get_session() as session:
        if ProjectRepository.find_by_id(session, project_id) is None:
            raise FormalReportNotFoundError("Project not found")
        return FormalReportRepository.find_by_project(session, project_id)


def get_formal_report(project_id: UUID, report_id: UUID) -> FormalReport:
    with get_session() as session:
        report = FormalReportRepository.find_by_id(session, report_id)
        if report is None or report.project_id != project_id:
            raise FormalReportNotFoundError("Formal report not found")
        return report


def _document_number(report_id: UUID) -> str:
    return f"GEO-{datetime.now(timezone.utc):%Y%m%d}-{str(report_id).split('-')[0].upper()}"


def _flow_run_id(flow_run: object) -> object:
    flow_run_id = getattr(flow_run, "id", None)
    if flow_run_id is None:
        raise RuntimeError("Prefect did not return a flow run ID")
    return flow_run_id
