import { ApiError } from "@/api/client";
import type { PipelineRun, PipelineRunStatus, PipelineRunTrigger } from "@/api/types";

export const ACTIVE_PIPELINE_STATUSES = new Set<PipelineRunStatus>([
  "PENDING_SUBMISSION",
  "QUEUED",
  "RUNNING",
  "CANCELLING",
]);

export const TERMINAL_PIPELINE_STATUSES = new Set<PipelineRunStatus>([
  "SUCCEEDED",
  "FAILED",
  "CANCELLED",
]);

export function isActivePipelineStatus(status: PipelineRunStatus): boolean {
  return ACTIVE_PIPELINE_STATUSES.has(status);
}

export function isTerminalPipelineStatus(status: PipelineRunStatus): boolean {
  return TERMINAL_PIPELINE_STATUSES.has(status);
}

export function canCancelPipelineStatus(status: PipelineRunStatus): boolean {
  return isActivePipelineStatus(status) && status !== "CANCELLING";
}

export function canRetryPipelineRun(run: PipelineRun): boolean {
  return run.status === "FAILED" && run.retryable && run.attempt_number < 3;
}

export function retryWaitSeconds(run: PipelineRun, now = Date.now()): number {
  if (!run.retry_not_before) return 0;
  return Math.max(0, Math.ceil((new Date(run.retry_not_before).getTime() - now) / 1000));
}

export function activeRunFromError(error: unknown): PipelineRunTrigger | null {
  if (!(error instanceof ApiError) || error.status !== 409 || !error.detail) return null;
  const detail = error.detail as { active_run?: unknown };
  const activeRun = detail.active_run;
  if (!activeRun || typeof activeRun !== "object") return null;
  const candidate = activeRun as Partial<PipelineRunTrigger>;
  if (typeof candidate.id !== "string" || typeof candidate.status !== "string") return null;
  return candidate as PipelineRunTrigger;
}
