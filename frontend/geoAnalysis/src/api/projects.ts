import { apiJson } from "@/api/client";
import type {
  Project,
  ProjectAnalysisSummary,
  ProjectCreate,
  ProjectReportSummary,
  ProjectScoreHistory,
  ProjectDashboardAnalytics,
  ProjectUpdate,
  ProjectCrawlConfig,
} from "@/api/types";

export function listProjects(): Promise<Project[]> {
  return apiJson<Project[]>("/projects/");
}

export function createProject(values: ProjectCreate): Promise<Project> {
  return apiJson<Project>("/projects/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(values),
  });
}

export function getProject(projectId: string): Promise<Project> {
  return apiJson<Project>(`/projects/${projectId}`);
}

export function getProjectAnalysisSummary(projectId: string): Promise<ProjectAnalysisSummary> {
  return apiJson<ProjectAnalysisSummary>(`/projects/${projectId}/analysis-summary`);
}

export function getProjectReportSummary(projectId: string): Promise<ProjectReportSummary> {
  return apiJson<ProjectReportSummary>(`/reports/projects/${projectId}/pages?limit=1`);
}

export function getProjectScoreHistory(projectId: string): Promise<ProjectScoreHistory> {
  return apiJson<ProjectScoreHistory>(`/reports/projects/${projectId}/score-history`);
}

export function getProjectDashboardAnalytics(projectId: string): Promise<ProjectDashboardAnalytics> {
  return apiJson<ProjectDashboardAnalytics>(`/reports/projects/${projectId}/dashboard-analytics`);
}

export function updateProject(projectId: string, values: ProjectUpdate): Promise<Project> {
  return apiJson<Project>(`/projects/${projectId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(values),
  });
}

export function updateProjectCrawlConfig(
  projectId: string,
  values: ProjectCrawlConfig,
): Promise<Project> {
  return apiJson<Project>(`/projects/${projectId}/crawl-config`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(values),
  });
}

export function deleteProject(projectId: string): Promise<void> {
  return apiJson<void>(`/projects/${projectId}`, {
    method: "DELETE",
  });
}

