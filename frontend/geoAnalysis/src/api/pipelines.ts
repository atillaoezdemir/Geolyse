import { apiJson } from "@/api/client";
import type { PipelineRun, PipelineRunTrigger } from "@/api/types";

export function triggerProjectAnalysis(projectId: string): Promise<PipelineRunTrigger> {
  return apiJson<PipelineRunTrigger>("/pipelines/project-analysis/runs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: projectId }),
  });
}

export function getPipelineRun(runId: string): Promise<PipelineRun> {
  return apiJson<PipelineRun>(`/pipeline-runs/${runId}`);
}

export function listProjectPipelineRuns(projectId: string): Promise<PipelineRun[]> {
  return apiJson<PipelineRun[]>(`/projects/${projectId}/pipeline-runs`);
}

export function cancelPipelineRun(runId: string): Promise<PipelineRun> {
  return apiJson<PipelineRun>(`/pipeline-runs/${runId}/cancel`, {
    method: "POST",
  });
}
