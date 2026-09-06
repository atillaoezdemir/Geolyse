import { apiJson } from "@/api/client";
import type {
  BenchmarkCluster,
  BenchmarkClusterAnalytics,
  BenchmarkClusterMember,
  BenchmarkMemberConfigUpdateInput,
  BenchmarkPresetTemplate,
  CurriculumMatrixResponse,
  CurriculumSignal,
  CurriculumSignalUpdateInput,
} from "@/api/types";

export interface BenchmarkClusterCreatePayload {
  name: string;
  description?: string;
  preset_key?: string;
  saved_preset_id?: string;
  discipline?: string;
  projects?: Array<{
    project_id?: string;
    name?: string;
    domain?: string;
    website_url?: string;
    include_path_prefixes?: string[];
    exclude_path_prefixes?: string[];
    allowed_hosts?: string[];
    max_urls?: number;
    max_depth?: number;
    max_pdfs?: number;
    role?: "primary" | "competitor";
    sort_order?: number;
  }>;
}

export interface BenchmarkClusterUpdatePayload {
  name?: string;
  description?: string | null;
  discipline?: string;
}

export interface BenchmarkPresetSavePayload {
  name: string;
  description?: string;
  discipline: string;
  category?: string;
  projects: NonNullable<BenchmarkClusterCreatePayload["projects"]>;
}

export function listBenchmarkPresets(): Promise<BenchmarkPresetTemplate[]> {
  return apiJson<BenchmarkPresetTemplate[]>("/benchmarks/presets");
}

export function saveBenchmarkPreset(payload: BenchmarkPresetSavePayload): Promise<BenchmarkPresetTemplate> {
  return apiJson<BenchmarkPresetTemplate>("/benchmarks/presets", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
}

export function deleteBenchmarkPreset(presetId: string): Promise<void> {
  return apiJson<void>(`/benchmarks/presets/${presetId}`, { method: "DELETE" });
}

export function updateBenchmarkPreset(presetId: string, payload: BenchmarkPresetSavePayload): Promise<BenchmarkPresetTemplate> {
  return apiJson<BenchmarkPresetTemplate>(`/benchmarks/presets/${presetId}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
}

export function listBenchmarkClusters(): Promise<{ clusters: BenchmarkCluster[]; total_count: number }> {
  return apiJson<{ clusters: BenchmarkCluster[]; total_count: number }>("/benchmarks/");
}

export function createBenchmarkCluster(payload: BenchmarkClusterCreatePayload): Promise<BenchmarkCluster> {
  return apiJson<BenchmarkCluster>("/benchmarks/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function getBenchmarkCluster(clusterId: string): Promise<BenchmarkCluster> {
  return apiJson<BenchmarkCluster>(`/benchmarks/${clusterId}`);
}

export function updateBenchmarkCluster(
  clusterId: string,
  payload: BenchmarkClusterUpdatePayload,
): Promise<BenchmarkCluster> {
  return apiJson<BenchmarkCluster>(`/benchmarks/${clusterId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function deleteBenchmarkCluster(clusterId: string): Promise<void> {
  return apiJson<void>(`/benchmarks/${clusterId}`, {
    method: "DELETE",
  });
}

export function addBenchmarkMember(clusterId: string, projectId: string): Promise<BenchmarkClusterMember> {
  return apiJson<BenchmarkClusterMember>(`/benchmarks/${clusterId}/members`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: projectId }),
  });
}

export function removeBenchmarkMember(clusterId: string, projectId: string): Promise<void> {
  return apiJson<void>(`/benchmarks/${clusterId}/members/${projectId}`, { method: "DELETE" });
}

export function getBenchmarkAnalytics(clusterId: string): Promise<BenchmarkClusterAnalytics> {
  return apiJson<BenchmarkClusterAnalytics>(`/benchmarks/${clusterId}/analytics`);
}

export function triggerClusterAnalysis(
  clusterId: string,
): Promise<Array<{ project_id: string; pipeline_run_id?: string; status: string }>> {
  return apiJson<Array<{ project_id: string; pipeline_run_id?: string; status: string }>>(`/benchmarks/${clusterId}/trigger`, {
    method: "POST",
  });
}

export function saveBenchmarkPageMatch(
  clusterId: string,
  payload: { primary_page_id: string; competitor_page_id: string; match_type?: string; notes?: string },
): Promise<{ match_id: string; status: string }> {
  return apiJson<{ match_id: string; status: string }>(`/benchmarks/${clusterId}/matches`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function updateBenchmarkMemberConfig(
  clusterId: string,
  projectId: string,
  payload: BenchmarkMemberConfigUpdateInput,
): Promise<BenchmarkClusterMember> {
  return apiJson<BenchmarkClusterMember>(`/benchmarks/${clusterId}/members/${projectId}/config`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function getBenchmarkCurriculumMatrix(
  clusterId: string,
  discipline: string = "informatik",
): Promise<CurriculumMatrixResponse> {
  return apiJson<CurriculumMatrixResponse>(`/benchmarks/${clusterId}/curriculum-matrix?discipline=${encodeURIComponent(discipline)}`);
}

export function updateBenchmarkCurriculumSignal(
  clusterId: string,
  projectId: string,
  discipline: string,
  payload: CurriculumSignalUpdateInput,
): Promise<CurriculumSignal> {
  return apiJson<CurriculumSignal>(`/benchmarks/${clusterId}/curriculum-matrix/${projectId}?discipline=${encodeURIComponent(discipline)}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}
