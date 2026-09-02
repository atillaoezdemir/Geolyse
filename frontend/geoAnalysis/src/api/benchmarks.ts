import { apiJson } from "@/api/client";
import type {
  BenchmarkCluster,
  BenchmarkClusterAnalytics,
  BenchmarkPresetTemplate,
} from "@/api/types";

export interface BenchmarkClusterCreatePayload {
  name: string;
  description?: string;
  preset_key?: string;
  projects?: Array<{
    project_id: string;
    role?: "primary" | "competitor";
    sort_order?: number;
  }>;
}

export function listBenchmarkPresets(): Promise<BenchmarkPresetTemplate[]> {
  return apiJson<BenchmarkPresetTemplate[]>("/benchmarks/presets");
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

export function deleteBenchmarkCluster(clusterId: string): Promise<void> {
  return apiJson<void>(`/benchmarks/${clusterId}`, {
    method: "DELETE",
  });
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
