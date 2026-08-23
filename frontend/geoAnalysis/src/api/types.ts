export type ProjectStatus = "active" | "inactive" | "archived";
export type RecommendationStatus = "open" | "done" | "dismissed";
export type RecommendationPriority = "low" | "medium" | "high";
export type PageAnalysisStatus = "not_analyzed" | "queued" | "analyzing" | "completed" | "failed";
export type PageWorkflowStatus =
  | "not_analyzed"
  | "analyzing"
  | "needs_attention"
  | "completed"
  | "dismissed"
  | "failed";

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

export interface HistoricalCategoryScore {
  code: string;
  name: string;
  score: number;
}

export interface HistoricalScorePoint {
  analysis_at: string;
  evaluation_run_id: string;
  pipeline_run_id: string | null;
  overall_score: number | null;
  categories: HistoricalCategoryScore[];
}

export interface ProjectScoreHistory {
  project_id: string;
  score_min: number;
  score_max: number;
  points: HistoricalScorePoint[];
}

export type ProjectUpdate = Partial<
  Pick<
    Project,
    "name" | "website_url" | "sitemap_url" | "status" | "keywords" | "scan_interval_minutes"
  >
>;

export interface RecommendationTask {
  id: string;
  page_id: string;
  evaluation_run_id: string | null;
  description: string;
  reason: string | null;
  category: string | null;
  priority: RecommendationPriority;
  status: RecommendationStatus;
  completed_at: string | null;
  dismissed_at: string | null;
  dismissal_reason: string | null;
  created_at: string;
  updated_at: string;
}

export interface PageTask {
  page_id: string;
  title: string | null;
  url: string;
  crawl_status: string;
  analysis_status: PageAnalysisStatus;
  workflow_status: PageWorkflowStatus;
  content_type: string | null;
  recommendation_count: number;
  open_recommendation_count: number;
  done_recommendation_count: number;
  dismissed_recommendation_count: number;
  highest_priority: RecommendationPriority | null;
  last_analyzed_at: string | null;
  last_crawled_at: string | null;
  analysis_error: string | null;
  recommendations: RecommendationTask[];
}

export interface ProjectTaskList {
  project_id: string;
  summary: {
    total_pages: number;
    pages_requiring_action: number;
    open_recommendations: number;
    high_priority_recommendations: number;
    completed_recommendations: number;
    dismissed_recommendations: number;
  };
  total: number;
  limit: number;
  offset: number;
  pages: PageTask[];
}

export interface RecommendationTaskUpdate {
  status?: RecommendationStatus;
  priority?: RecommendationPriority;
  dismissal_reason?: string | null;
}

export interface PageAnalysisTrigger {
  pipeline_run_id: string;
  status: PipelineRunStatus;
}
