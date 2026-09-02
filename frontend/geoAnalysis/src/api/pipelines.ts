import { apiJson, withBrowserIdempotencyKey } from "@/api/client";
import type { PipelineRun, PipelineRunTrigger } from "@/api/types";

export function triggerProjectAnalysis(
  projectId: string,
  idempotencyKey?: string,
): Promise<PipelineRunTrigger> {
  return withBrowserIdempotencyKey(
    `project-analysis:${projectId}`,
    (key) => apiJson<PipelineRunTrigger>("/pipelines/project-analysis/runs", {
      method: "POST",
      headers: requestHeaders(key, true),
      body: JSON.stringify({ project_id: projectId }),
    }),
    idempotencyKey,
  );
}

export function getPipelineRun(runId: string): Promise<PipelineRun> {
  return apiJson<PipelineRun>(`/pipeline-runs/${runId}`);
}

export function listProjectPipelineRuns(projectId: string): Promise<PipelineRun[]> {
  return apiJson<PipelineRun[]>(`/projects/${projectId}/pipeline-runs`);
}

export function cancelPipelineRun(runId: string): Promise<PipelineRunTrigger> {
  return apiJson<PipelineRunTrigger>(`/pipeline-runs/${runId}/cancel`, {
    method: "POST",
  });
}

export function retryPipelineRun(runId: string): Promise<PipelineRunTrigger> {
  return apiJson<PipelineRunTrigger>(`/pipeline-runs/${runId}/retry`, {
    method: "POST",
  });
}

function requestHeaders(idempotencyKey: string | undefined, json = false): HeadersInit {
  return {
    ...(json ? { "Content-Type": "application/json" } : {}),
    ...(idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {}),
  };
}
