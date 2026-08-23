export type ProjectStatus = "active" | "inactive" | "archived";

export interface Project {
  id: string;
  name: string;
  domain: string;
  base_url: string;
  website_url: string;
  sitemap_url: string;
  keywords: string[];
  data_sources: Array<Record<string, unknown>>;
  allowed_hosts: string[];
  include_path_prefixes: string[];
  exclude_path_prefixes: string[];
  max_urls: number;
  max_depth: number;
  max_pdfs: number;
  max_pdfs_per_page: number;
  respect_robots_txt: boolean;
  request_timeout: number;
  retry_count: number;
  concurrency_limit: number;
  scan_interval_minutes: number | null;
  last_scan_at: string | null;
  status: ProjectStatus;
}

export interface ProjectAnalysisSummary {
  project: Project;
  urls: {
    total: number;
    pending: number;
    processing: number;
    done: number;
    failed: number;
  };
  pdfs: {
    total: number;
    parsed: number;
    failed: number;
  };
  evaluations: {
    evaluated_pages: number;
  };
  last_crawled_at: string | null;
  last_pdf_fetched_at: string | null;
  latest_run: PipelineRunSummary | null;
}

export type PipelineRunStatus = "QUEUED" | "RUNNING" | "SUCCEEDED" | "FAILED" | "CANCELLED";

export interface PipelineRunSummary {
  id: string;
  status: PipelineRunStatus;
  current_stage: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  urls_discovered: number;
  urls_processed: number;
  pdfs_discovered: number;
  pdfs_parsed: number;
  pages_sent_to_llm: number;
  error_count: number;
  provider: string | null;
  model: string | null;
}

export interface ProjectReportSummary {
  score_contract_version: string;
  aggregation_method: string;
  project_score: number | null;
  project_stars: number | null;
  aggregate_score: number | null;
  scored_pages: number;
  total_pages: number;
  status_counts: {
    total: number;
    pending: number;
    processing: number;
    done: number;
    failed: number;
    scored: number;
  };
}

export type ProjectUpdate = Partial<
  Pick<
    Project,
    "name" | "website_url" | "sitemap_url" | "status" | "keywords" | "scan_interval_minutes"
  >
>;
