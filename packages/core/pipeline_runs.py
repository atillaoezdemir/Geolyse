from __future__ import annotations

import enum
from collections.abc import Mapping


class PipelineRunStatus(str, enum.Enum):
    PENDING_SUBMISSION = "PENDING_SUBMISSION"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    CANCELLING = "CANCELLING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class PipelineRunCancellationReason(str, enum.Enum):
    USER = "USER"
    STALE_TIMEOUT = "STALE_TIMEOUT"


class PipelineRunTransitionResult(str, enum.Enum):
    CHANGED = "CHANGED"
    UNCHANGED = "UNCHANGED"


class CompletionNotificationStatus(str, enum.Enum):
    NOT_REQUESTED = "NOT_REQUESTED"
    PENDING = "PENDING"
    SENDING = "SENDING"
    SENT = "SENT"
    SKIPPED = "SKIPPED"
    FAILED = "FAILED"


class PipelineRunFailureCode(str, enum.Enum):
    SUBMISSION_EXHAUSTED = "SUBMISSION_EXHAUSTED"
    PREFECT_FAILED = "PREFECT_FAILED"
    PREFECT_CRASHED = "PREFECT_CRASHED"
    PREFECT_RUN_MISSING = "PREFECT_RUN_MISSING"
    STALE_TIMEOUT = "STALE_TIMEOUT"
    EXECUTION_FAILED = "EXECUTION_FAILED"


class PipelineRunStageStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


class PipelineStageName(str, enum.Enum):
    DISCOVERY = "discovery"
    HTML_CRAWL = "html_crawl"
    PDF_PROCESSING = "pdf_processing"
    PAGE_CLASSIFICATION = "page_classification"
    PAGE_AUDIT = "page_audit"
    LLM_EVALUATION = "llm_evaluation"
    PDF_LLM_EVALUATION = "pdf_llm_evaluation"
    PAGE_CONTENT_AGGREGATION = "page_content_aggregation"
    PROJECT_CONTENT_AGGREGATION = "project_content_aggregation"
    COMPARISON_REPORT = "comparison_report"
    FORMAL_REPORT_GENERATION = "formal_report_generation"


class InvalidPipelineRunTransitionError(ValueError):
    def __init__(self, current_status: PipelineRunStatus, new_status: PipelineRunStatus) -> None:
        super().__init__(
            f"Invalid pipeline run status transition: {current_status.value} -> "
            f"{new_status.value}"
        )
        self.current_status = current_status
        self.new_status = new_status


TERMINAL_PIPELINE_RUN_STATUSES = frozenset(
    {
        PipelineRunStatus.SUCCEEDED,
        PipelineRunStatus.FAILED,
        PipelineRunStatus.CANCELLED,
    }
)

ACTIVE_PIPELINE_RUN_STATUSES = frozenset(
    {
        PipelineRunStatus.PENDING_SUBMISSION,
        PipelineRunStatus.QUEUED,
        PipelineRunStatus.RUNNING,
        PipelineRunStatus.CANCELLING,
    }
)

ALLOWED_PIPELINE_RUN_TRANSITIONS: Mapping[PipelineRunStatus, frozenset[PipelineRunStatus]] = {
    PipelineRunStatus.PENDING_SUBMISSION: frozenset(
        {
            PipelineRunStatus.QUEUED,
            PipelineRunStatus.RUNNING,
            PipelineRunStatus.CANCELLING,
            PipelineRunStatus.SUCCEEDED,
            PipelineRunStatus.FAILED,
            PipelineRunStatus.CANCELLED,
        }
    ),
    PipelineRunStatus.QUEUED: frozenset(
        {
            PipelineRunStatus.PENDING_SUBMISSION,
            PipelineRunStatus.RUNNING,
            PipelineRunStatus.CANCELLING,
            PipelineRunStatus.SUCCEEDED,
            PipelineRunStatus.FAILED,
            PipelineRunStatus.CANCELLED,
        }
    ),
    PipelineRunStatus.RUNNING: frozenset(
        {
            PipelineRunStatus.SUCCEEDED,
            PipelineRunStatus.FAILED,
            PipelineRunStatus.CANCELLED,
            PipelineRunStatus.CANCELLING,
        }
    ),
    PipelineRunStatus.CANCELLING: frozenset(
        {
            PipelineRunStatus.SUCCEEDED,
            PipelineRunStatus.FAILED,
            PipelineRunStatus.CANCELLED,
        }
    ),
    PipelineRunStatus.SUCCEEDED: frozenset(),
    PipelineRunStatus.FAILED: frozenset(),
    PipelineRunStatus.CANCELLED: frozenset(),
}

MAX_PIPELINE_RUN_ERROR_TYPE_LENGTH = 100
MAX_PIPELINE_RUN_ERROR_MESSAGE_LENGTH = 500


def validate_pipeline_run_transition(
    current_status: PipelineRunStatus,
    new_status: PipelineRunStatus,
) -> None:
    if current_status == new_status:
        return
    if new_status in ALLOWED_PIPELINE_RUN_TRANSITIONS[current_status]:
        return

    raise InvalidPipelineRunTransitionError(
        current_status=current_status,
        new_status=new_status,
    )


def is_terminal_pipeline_run_status(status: PipelineRunStatus) -> bool:
    return status in TERMINAL_PIPELINE_RUN_STATUSES


def is_active_pipeline_run_status(status: PipelineRunStatus) -> bool:
    return status in ACTIVE_PIPELINE_RUN_STATUSES


def sanitize_pipeline_error_type(error_type: str | None) -> str | None:
    if error_type is None:
        return None

    sanitized = error_type.strip()[:MAX_PIPELINE_RUN_ERROR_TYPE_LENGTH]
    return sanitized or None


def sanitize_pipeline_error_message(error_message: str | None) -> str | None:
    if error_message is None:
        return None

    sanitized = " ".join(error_message.split())
    return sanitized[:MAX_PIPELINE_RUN_ERROR_MESSAGE_LENGTH] or None


def sanitized_pipeline_exception_type(exc: BaseException) -> str:
    return sanitize_pipeline_error_type(type(exc).__name__) or "Exception"


def sanitized_pipeline_exception_message(exc: BaseException) -> str:
    return sanitize_pipeline_error_message(str(exc)) or "Pipeline execution failed"
