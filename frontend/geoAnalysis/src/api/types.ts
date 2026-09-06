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

export interface AdminProfile {
  id: string;
  username: string;
  email: string | null;
  first_name?: string | null;
  last_name?: string | null;
  created_at: string;
}

export interface AdminProfileUpdate {
  username?: string;
  email?: string;
  first_name?: string | null;
  last_name?: string | null;
}

export interface PasswordChange {
  current_password: string;
  new_password: string;
  new_password_confirmation: string;
}

export interface Project {
  id: string;
  created_at: string;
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
  worker_limit: number;
  ai_limit: number;
  respect_robots_txt: boolean;
  request_timeout: number;
  retry_count: number;
  concurrency_limit: number;
  scan_interval_minutes: number | null;
  last_scan_at: string | null;
  status: ProjectStatus;
}

export interface ProjectCreate {
  name: string;
  website_url: string;
  sitemap_url?: string;
  keywords?: string[];
  allowed_hosts?: string[];
  include_path_prefixes?: string[];
  exclude_path_prefixes?: string[];
  max_urls?: number;
  max_depth?: number;
  max_pdfs?: number;
  max_pdfs_per_page?: number;
  worker_limit?: number;
  ai_limit?: number;
  respect_robots_txt?: boolean;
  request_timeout?: number;
  retry_count?: number;
  concurrency_limit?: number;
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

export type ProjectUrlScopeRuleType = "include" | "exclude";
export interface ProjectUrlScopeRule { id: string; url: string; rule_type: ProjectUrlScopeRuleType; created_at: string; }
export interface ProjectUrlScope { rules: ProjectUrlScopeRule[]; }
export interface ProjectUrlScopeMutation { scope: ProjectUrlScope; pipeline_run_id: string | null; }

export type PipelineRunStatus =
  | "PENDING_SUBMISSION"
  | "QUEUED"
  | "RUNNING"
  | "CANCELLING"
  | "SUCCEEDED"
  | "FAILED"
  | "CANCELLED";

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
  pdfs_reused: number;
  pages_sent_to_llm: number;
  pages_reused: number;
  error_count: number;
  provider: string | null;
  model: string | null;
}

export interface PipelineRunStage {
  id: string;
  name: string;
  status: PipelineRunStatus | "SKIPPED";
  attempt: number;
  prefect_flow_run_id: string | null;
  started_at: string | null;
  completed_at: string | null;
  metrics: Record<string, unknown>;
  error_count: number;
  failure_reason: string | null;
}

export interface PipelineRun extends PipelineRunSummary {
  pipeline: string;
  prefect_flow_run_id: string | null;
  project_id: string | null;
  error_type: string | null;
  error_message: string | null;
  config: Record<string, unknown>;
  result_summary: Record<string, unknown>;
  input_tokens: number;
  output_tokens: number;
  thinking_tokens: number;
  total_tokens: number;
  estimated_cost: number | null;
  cost_currency: string | null;
  root_run_id: string | null;
  retry_of_run_id: string | null;
  attempt_number: number;
  idempotency_key: string | null;
  submission_attempts: number;
  next_submission_at: string | null;
  heartbeat_at: string | null;
  last_prefect_state: string | null;
  last_prefect_state_at: string | null;
  last_reconciled_at: string | null;
  reconcile_failures: number;
  stale_observations: number;
  cancellation_requested_at: string | null;
  cancellation_reason: "USER" | "STALE_TIMEOUT" | null;
  failure_code: string | null;
  retryable: boolean;
  retry_not_before: string | null;
  stages: PipelineRunStage[];
}

export interface PipelineRunTrigger {
  id: string;
  pipeline: string;
  status: PipelineRunStatus;
  prefect_flow_run_id: string | null;
  project_id: string | null;
  disposition: "created" | "replayed";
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
  page_count: number;
  score_bands: Array<{ label: string; count: number }>;
}

export interface ProjectScoreHistory {
  project_id: string;
  score_min: number;
  score_max: number;
  points: HistoricalScorePoint[];
}

export interface ProjectDashboardAnalytics {
  project_id: string;
  current_evaluation_run_id: string | null;
  previous_evaluation_run_id: string | null;
  current_score: number | null;
  previous_score: number | null;
  score_delta: number | null;
  current_page_count: number;
  previous_page_count: number;
  current_pdf_average: number | null;
  previous_pdf_average: number | null;
  current_pdf_count: number;
  previous_pdf_count: number;
  current_open_recommendations: number;
  previous_open_recommendations: number | null;
  score_bands: Array<{ label: string; count: number }>;
  page_movers: Array<{ page_id: string; title: string | null; url: string; previous_score: number | null; current_score: number | null; delta: number | null }>;
  estimated_cost?: number | null;
  cost_currency?: string | null;
}

export interface WorkspaceProjectRunPoint {
  analysis_at: string;
  score: number | null;
}

export interface WorkspaceProjectSummary {
  project: Pick<Project, "id" | "name" | "domain" | "website_url">;
  score: number | null;
  previous_score: number | null;
  score_delta: number | null;
  scored_pages: number;
  total_pages: number;
  score_coverage: number | null;
  urls_done: number;
  urls_total: number;
  urls_failed: number;
  pdfs_parsed: number;
  pdfs_total: number;
  pdfs_failed: number;
  pdf_score_average: number | null;
  open_actions: number;
  high_priority_actions: number;
  latest_run_status: string | null;
  latest_run_stage: string | null;
  latest_run_at: string | null;
  history: WorkspaceProjectRunPoint[];
  estimated_cost?: number | null;
}

export interface WorkspaceOverview {
  project_count: number;
  portfolio_score: number | null;
  scored_pages: number;
  total_pages: number;
  score_coverage: number | null;
  active_analyses: number;
  crawl_pdf_failures: number;
  open_actions: number;
  high_priority_actions: number;
  projects: WorkspaceProjectSummary[];
  total_spend?: number | null;
  cost_currency?: string | null;
}

export type ProjectUpdate = Partial<
  Pick<
    Project,
    "name" | "website_url" | "sitemap_url" | "status" | "keywords" | "scan_interval_minutes"
  >
>;

export type ProjectCrawlConfig = Pick<
  Project,
  | "allowed_hosts"
  | "include_path_prefixes"
  | "exclude_path_prefixes"
  | "max_urls"
  | "max_depth"
  | "max_pdfs"
  | "max_pdfs_per_page"
  | "worker_limit"
  | "ai_limit"
  | "respect_robots_txt"
  | "request_timeout"
  | "retry_count"
  | "concurrency_limit"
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
  disposition: "created" | "replayed";
}

export type ScoreStatus = "completed" | "partial" | "pending" | "failed" | "not_available";

export type ReportRecommendation = string | {
  priority?: "low" | "medium" | "high" | "unknown";
  recommendation?: string;
  reason?: string;
};

export interface ReportPdfOverview {
  status: string;
  pdf_count: number;
  completed_count: number;
  overall_score: number | null;
  summary: string | null;
  strengths: string[];
  gaps: string[];
  recommendations: ReportRecommendation[];
}

export interface ReportPageContentEvaluation {
  evaluation_run_id: string;
  status: string;
  score: number | null;
  summary: string | null;
  html_strengths: string[];
  html_gaps: string[];
  pdf_contributions: string[];
  cross_content_issues: string[];
  recommendations: ReportRecommendation[];
  provider: string;
  model: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  linked_pdf_count: number;
  included_pdf_count: number;
  unavailable_pdf_count: number;
}

export interface ReportProjectContentEvaluation {
  evaluation_run_id: string;
  status: string;
  score: number | null;
  summary: string | null;
  strongest_topics: string[];
  recurring_gaps: string[];
  prioritized_recommendations: ReportRecommendation[];
  page_count: number;
  provider: string;
  model: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  requested_page_count: number;
  included_page_count: number;
  unavailable_page_count: number;
}

export interface ReportPdfEvaluation {
  evaluation_run_id: string | null;
  pdf_document_id: string;
  title: string | null;
  url: string;
  status: string;
  score: number | null;
  summary: string | null;
  strengths: string[];
  gaps: string[];
  recommendations: ReportRecommendation[];
  extraction_quality_issues: string[];
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  error_message: string | null;
}

export interface ReportPdfRow {
  pdf_document_id: string;
  url: string;
  title: string | null;
  file_name: string | null;
  document_status: string;
  score_status: ScoreStatus;
  score: number | null;
  page_count: number | null;
  source_page_count: number;
  fetched_at: string | null;
  extraction_complete: boolean;
  has_ocr: boolean;
  error_message: string | null;
}

export interface ReportPdfList {
  project: Pick<Project, "id" | "name" | "domain" | "website_url">;
  total: number;
  limit: number;
  offset: number;
  status_counts: {
    total: number;
    pending: number;
    processing: number;
    done: number;
    failed: number;
    scored: number;
  };
  score_average: number | null;
  documents: ReportPdfRow[];
}

export interface ReportPdfDetail extends ReportPdfRow {
  final_url: string | null;
  content_type: string | null;
  content_length: number | null;
  confidence: number | null;
  pages_needing_ocr: number[];
  pages_ocr_processed: number[];
  pages_with_tables: number[];
  pages_with_columns: number[];
  is_complex_layout: boolean;
  has_encoding_issues: boolean;
  evaluation: ReportPdfEvaluation | null;
  source_pages: Array<{
    page_id: string;
    url: string;
    title: string | null;
    anchor_text: string | null;
  }>;
}

export interface ReportPage {
  page_id: string;
  url: string;
  title: string | null;
  h1: string | null;
  status: string;
  last_crawled: string | null;
  last_analyzed: string | null;
  score: number | null;
  stars: number | null;
  content_type: string | null;
  summary: string | null;
  gaps: string[];
  score_status: ScoreStatus;
  pdf_overview: ReportPdfOverview | null;
  page_content_evaluation: ReportPageContentEvaluation | null;
  open_recommendation_count: number;
  highest_recommendation_priority: string | null;
}

export interface ReportPageDetail extends ReportPage {
  content_preview: string | null;
  error: string | null;
  provider: string | null;
  model: string | null;
  started_at: string | null;
  finished_at: string | null;
  recommended_actions: string[];
  criteria: Array<{
    criterion_code: string | null;
    criterion_name: string | null;
    score: number | null;
    score_max: number | null;
    normalized_score: number | null;
    summary: string | null;
    gaps: string[];
    recommendations: string[];
  }>;
  steps: Array<{
    step_code: string;
    criterion_code: string | null;
    status: string;
    parse_status: string | null;
    score: number | null;
    score_max: number | null;
    prompt_template: string;
    rendered_prompt: string;
    raw_response: string | null;
    parsed_output: Record<string, unknown> | null;
  }>;
  linked_pdf_evaluations: ReportPdfEvaluation[];
  page_audit: {
    audit_run_id: string;
    status: string;
    audit_version: string;
    declared_language: string | null;
    detected_language: string | null;
    language_confidence: number | null;
    completed_at: string | null;
    valid_count: number;
    missing_count: number;
    not_applicable_count: number;
    signals: Array<{
      signal_key: string;
      instance_key: string;
      status: string;
      detector: string;
      evidence_excerpt: string | null;
      details: Record<string, unknown>;
    }>;
  } | null;
  score_provenance: {
    source: "html_pdf" | "html" | "unavailable";
    overall_score: number | null;
    criteria_score_average: number | null;
    scored_criteria_count: number;
    total_criteria_count: number;
    explanation: string;
  };
  source_pipeline_run_id: string | null;
  actions: Array<{
    id: string;
    source: string;
    title: string;
    problem: string;
    recommendation: string | null;
    priority: string;
    evidence_excerpt: string | null;
    criterion_code: string | null;
    step_code: string | null;
  }>;
}

export interface ReportPageList {
  project: Pick<Project, "id" | "name" | "domain" | "website_url">;
  status_counts: {
    total: number;
    pending: number;
    processing: number;
    done: number;
    failed: number;
    scored: number;
  };
  project_score: number | null;
  project_stars: number | null;
  aggregate_score: number | null;
  scored_pages: number;
  total_pages: number;
  project_total_pages: number;
  page_score_sum: number;
  page_score_average: number | null;
  page_score_count: number;
  limit: number;
  offset: number;
  sort_by: string;
  sort_direction: string;
  pages: ReportPage[];
  project_content_evaluation: ReportProjectContentEvaluation | null;
}

export type FormalReportLanguage = "en" | "de";
export type FormalReportStatus = "queued" | "generating" | "completed" | "failed";

export interface FormalReport {
  id: string;
  project_id: string;
  source_pipeline_run_id: string;
  generation_pipeline_run_id: string;
  language: FormalReportLanguage;
  status: FormalReportStatus;
  document_number: string;
  archive_version: number;
  created_at: string;
  file_name: string | null;
  generated_at: string | null;
  error_message: string | null;
  provider: string | null;
  model: string | null;
  input_tokens: number;
  output_tokens: number;
  thinking_tokens: number;
  total_tokens: number;
  estimated_cost: number | string | null;
  cost_currency: string | null;
  download_url: string | null;
  preview_url: string | null;
}

export interface BenchmarkClusterMember {
  project_id: string;
  name: string;
  domain: string;
  website_url: string;
  role: "primary" | "competitor";
  sort_order: number;
  include_path_prefixes?: string[];
  allowed_hosts?: string[];
  max_urls?: number;
  max_pdfs?: number;
  max_depth?: number;
  exclude_path_prefixes?: string[];
  sitemap_url?: string | null;
}

export interface BenchmarkCluster {
  id: string;
  name: string;
  description: string | null;
  preset_key: string | null;
  discipline: string;
  members: BenchmarkClusterMember[];
  created_at: string;
  updated_at: string;
}

export interface BenchmarkPresetUniversity {
  name: string;
  domain: string;
  website_url: string;
  sitemap_url?: string;
  role: "primary" | "competitor";
  faculty_name?: string;
  include_path_prefixes?: string[];
  exclude_path_prefixes?: string[];
  allowed_hosts?: string[];
  max_urls?: number;
  max_depth?: number;
  max_pdfs?: number;
}

export interface BenchmarkMemberConfigUpdateInput {
  website_url?: string;
  include_path_prefixes?: string[];
  exclude_path_prefixes?: string[];
  allowed_hosts?: string[];
  max_urls?: number;
  max_depth?: number;
  max_pdfs?: number;
}

export interface BenchmarkPresetTemplate {
  id?: string | null;
  preset_key: string;
  title: string;
  description: string;
  category: string;
  discipline: string;
  source?: "system" | "workspace";
  suggested_projects: BenchmarkPresetUniversity[];
}

export interface BenchmarkLeaderboardItem {
  project_id: string;
  name: string;
  domain: string;
  website_url: string;
  role: "primary" | "competitor";
  sort_order: number;
  overall_score: number;
  star_rating: number;
  total_pages: number;
  status: "completed" | "running" | "queued" | "failed" | "not_analyzed" | "ready" | string;
  latest_pipeline_run_id?: string | null;
  latest_stage?: string | null;
  error_message?: string | null;
  criteria: Record<string, number>;
  categories: Record<string, { name: string; score: number; count: number }>;
  estimated_cost?: number | null;
}

export interface BenchmarkRadarOverlay {
  criterion_code: string;
  criterion_name: string;
  scores: Record<string, number | null>;
}

export interface BenchmarkCategoryComparison {
  category_code: string;
  category_name: string;
  project_scores: Record<string, { score: number | null; count: number }>;
}

export interface BenchmarkPageDuel {
  match_id: string;
  match_type: string;
  primary_page: {
    id: string;
    url: string;
    title: string;
    score: number;
  };
  competitor_page: {
    id: string;
    project_id: string;
    url: string;
    title: string;
    score: number;
  };
  competitor_name: string;
  winner: "primary" | "competitor";
  notes: string | null;
}

export interface BenchmarkClusterAnalytics {
  cluster_id: string;
  name: string;
  description: string | null;
  preset_key: string | null;
  leaderboard: BenchmarkLeaderboardItem[];
  radar_overlay: BenchmarkRadarOverlay[];
  category_benchmarks: BenchmarkCategoryComparison[];
  page_duels: BenchmarkPageDuel[];
}

export interface CurriculumSignal {
  degree: string;
  standard_semesters: number;
  ects: number;
  praxissemester_info: string;
  has_mandatory_internship: boolean;
  internship_weeks?: string | null;
  vorpraxis_info: string;
  admission_status: string;
  is_nc_free: boolean;
  application_window: string;
  intakes: string[];
  study_model: string;
  twin_or_international: string;
  semester_fee: string;
  campus_location: string;
  accreditation: string;
  career_profiles: string[];
  geo_positioning_summary: string;
  evidence_source_url?: string | null;
  last_verified_date: string;
}

export interface CurriculumProgramComparison {
  project_id: string;
  name: string;
  domain: string;
  website_url: string;
  role: "primary" | "competitor";
  sort_order: number;
  signal: CurriculumSignal;
}

export interface CurriculumMatrixResponse {
  cluster_id: string;
  discipline: string;
  available_disciplines: string[];
  primary_institution?: CurriculumProgramComparison | null;
  competitors: CurriculumProgramComparison[];
  all_members: CurriculumProgramComparison[];
}

export interface CurriculumSignalUpdateInput {
  degree?: string;
  standard_semesters?: number;
  ects?: number;
  praxissemester_info?: string;
  has_mandatory_internship?: boolean;
  internship_weeks?: string;
  vorpraxis_info?: string;
  admission_status?: string;
  is_nc_free?: boolean;
  application_window?: string;
  study_model?: string;
  twin_or_international?: string;
  semester_fee?: string;
  campus_location?: string;
  accreditation?: string;
  geo_positioning_summary?: string;
}

// ==========================================
// Copilot Chat & Assistant Types
// ==========================================

export type CopilotSourceType = "help_article" | "project_data";

export interface CopilotSource {
  type: CopilotSourceType;
  id?: string | null;
  title: string;
}

export interface CopilotNavigationAction {
  id: string;
  label: string;
  href: string;
}

export type CopilotActionStatus =
  | "offered"
  | "confirmed"
  | "cancelled"
  | "expired"
  | "failed"
  | "succeeded";

export interface CopilotPendingAction {
  id: string;
  action_type: string;
  description: string;
  expires_at: string;
  confirmation_token: string;
  status: CopilotActionStatus | string;
  preview?: CopilotActionPreview | null;
}

export interface CopilotActionPreview {
  title: string;
  target: string;
  changes: string[];
  impact: string;
  reversible: boolean;
  may_start_processing: boolean;
  follow_up_href?: string | null;
}

export interface CopilotMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources: CopilotSource[];
  actions: CopilotNavigationAction[];
  suggested_prompts: string[];
  pending_action?: CopilotPendingAction | null;
  model?: string | null;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  estimated_cost?: number | string | null;
  cost_currency?: string | null;
  created_at: string;
}

export interface CopilotConversation {
  id: string;
  project_id: string | null;
  locale: string;
  summary?: string | null;
  last_message_at?: string | null;
  expires_at: string;
  created_at: string;
}

export interface CopilotConversationDetail extends CopilotConversation {
  messages: CopilotMessage[];
}

export interface CopilotConversationCreateInput {
  project_id?: string | null;
  locale?: string;
}

export interface CopilotConversationUpdateInput {
  summary: string;
}

export interface CopilotPageContext {
  screen_type: string;
  screen_title: string;
  screen_param?: string | null;
  project_name?: string | null;
}

export interface CopilotMessageCreateInput {
  content: string;
  page_context?: CopilotPageContext;
}

export interface CopilotActionResult {
  action_id: string;
  status: string;
  result: Record<string, unknown>;
}
