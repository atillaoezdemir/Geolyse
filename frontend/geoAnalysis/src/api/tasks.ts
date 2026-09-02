import { apiJson, withBrowserIdempotencyKey } from "@/api/client";
import type {
  PageAnalysisTrigger,
  ProjectTaskList,
  RecommendationTask,
  RecommendationTaskUpdate,
} from "@/api/types";

export interface TaskListQuery {
  status?: string;
  sort?: string;
  search?: string;
  limit?: number;
  offset?: number;
}

export function listProjectTasks(
  projectId: string,
  query: TaskListQuery = {},
): Promise<ProjectTaskList> {
  const params = new URLSearchParams();
  if (query.status) params.set("status", query.status);
  if (query.sort) params.set("sort", query.sort);
  if (query.search) params.set("search", query.search);
  if (query.limit !== undefined) params.set("limit", String(query.limit));
  if (query.offset !== undefined) params.set("offset", String(query.offset));
  const suffix = params.size ? `?${params.toString()}` : "";
  return apiJson<ProjectTaskList>(`/projects/${projectId}/tasks${suffix}`);
}

export function updateRecommendationTask(
  projectId: string,
  recommendationId: string,
  payload: RecommendationTaskUpdate,
): Promise<RecommendationTask> {
  return apiJson<RecommendationTask>(
    `/projects/${projectId}/recommendations/${recommendationId}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    },
  );
}

export function triggerPageAnalysis(
  projectId: string,
  pageId: string,
  idempotencyKey?: string,
): Promise<PageAnalysisTrigger> {
  return withBrowserIdempotencyKey(
    `page-analysis:${projectId}:${pageId}`,
    (key) => apiJson<PageAnalysisTrigger>(
      `/projects/${projectId}/pages/${pageId}/analysis`,
      { method: "POST", headers: { "Idempotency-Key": key } },
    ),
    idempotencyKey,
  );
}
