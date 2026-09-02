import { apiBaseUrl, apiJson } from "@/api/client";
import { apiFetch } from "@/lib/auth";
import type { FormalReport, FormalReportLanguage, ReportPageDetail, ReportPageList, ReportPdfDetail, ReportPdfList, WorkspaceOverview } from "@/api/types";

export function createFormalReport(projectId: string, sourcePipelineRunId: string, language: FormalReportLanguage): Promise<FormalReport> {
  return apiJson<FormalReport>(`/reports/projects/${projectId}/formal-reports`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source_pipeline_run_id: sourcePipelineRunId, language }),
  });
}

export function getFormalReports(projectId: string): Promise<FormalReport[]> {
  return apiJson<FormalReport[]>(`/reports/projects/${projectId}/formal-reports`);
}

export async function downloadFormalReport(projectId: string, report: FormalReport): Promise<void> {
  if (!report.download_url) throw new Error("The PDF is not ready yet.");
  const response = await apiFetch(`${apiBaseUrl}${report.download_url}`);
  if (!response.ok) throw new Error("The PDF could not be downloaded.");
  const href = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = href; link.download = report.file_name || `${report.document_number}.pdf`;
  link.click(); URL.revokeObjectURL(href);
}

export async function previewFormalReport(report: FormalReport): Promise<void> {
  if (!report.preview_url) throw new Error("The PDF is not ready yet.");
  const response = await apiFetch(`${apiBaseUrl}${report.preview_url}`);
  if (!response.ok) throw new Error("The PDF preview could not be opened.");
  const href = URL.createObjectURL(await response.blob());
  window.open(href, "_blank", "noopener,noreferrer");
  window.setTimeout(() => URL.revokeObjectURL(href), 60_000);
}

export function getWorkspaceOverview(): Promise<WorkspaceOverview> {
  return apiJson<WorkspaceOverview>("/reports/workspace/overview");
}

export function getProjectReportPages({
  projectId,
  search,
  status,
  limit = 50,
  offset = 0,
  sortBy = "title",
  sortDirection = "asc",
}: {
  projectId: string;
  search?: string;
  status?: string;
  limit?: number;
  offset?: number;
  sortBy?: string;
  sortDirection?: "asc" | "desc";
}): Promise<ReportPageList> {
  const params = new URLSearchParams({ limit: String(limit), offset: String(offset), sort_by: sortBy, sort_direction: sortDirection });
  if (search) params.set("search", search);
  if (status) params.set("status", status);
  return apiJson<ReportPageList>(`/reports/projects/${projectId}/pages?${params.toString()}`);
}

export function getProjectReportPageDetail(
  projectId: string,
  pageId: string,
): Promise<ReportPageDetail> {
  return apiJson<ReportPageDetail>(`/reports/projects/${projectId}/pages/${pageId}`);
}

export function getProjectReportPdfs({
  projectId,
  search,
  status,
  limit = 50,
  offset = 0,
}: {
  projectId: string;
  search?: string;
  status?: string;
  limit?: number;
  offset?: number;
}): Promise<ReportPdfList> {
  const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
  if (search) params.set("search", search);
  if (status) params.set("status", status);
  return apiJson<ReportPdfList>(`/reports/projects/${projectId}/pdfs?${params.toString()}`);
}

export function getProjectReportPdfDetail(
  projectId: string,
  pdfDocumentId: string,
): Promise<ReportPdfDetail> {
  return apiJson<ReportPdfDetail>(`/reports/projects/${projectId}/pdfs/${pdfDocumentId}`);
}
