import type {
  BenchmarkCluster,
  WorkspaceOverview,
  ProjectDashboardAnalytics,
  HistoricalScorePoint,
  BenchmarkClusterAnalytics,
  CurriculumMatrixResponse,
} from "@/api/types";

export type DashboardScope = "workspace" | "project" | "benchmark" | "project_changes";

export type WidgetCategory =
  | "kpi"
  | "charts"
  | "actions"
  | "data_table"
  | "intelligence"
  | "general";

export interface WidgetDefinition {
  id: string;
  scope: DashboardScope | "all";
  title: string;
  description?: string;
  category: WidgetCategory;
  defaultColSpan: number; // 1 to 12
  minColSpan: number;     // min cols (e.g. 3, 4, 6)
  defaultRowSpan: number; // grid row multiplier (e.g. 1, 2, 3)
  minRowSpan: number;     // min row span
  maxRowSpan?: number;    // optional per-widget safety limit; most widgets use the dashboard-wide limit
  iconName?: string;
  isSingleInstance?: boolean;
}

export interface UserWidgetItem {
  instanceId: string;
  widgetId: string;
  col: number;      // 0 - 11
  row: number;      // 0 - N
  colSpan: number;  // 1 - 12
  rowSpan: number;  // 1 - N
  x?: number;       // left position in pixels
  y?: number;       // top position in pixels
  widthPx?: number; // width in pixels
  heightPx?: number;// height in pixels
  order?: number;
}

export interface WorkspaceContextData {
  overview: WorkspaceOverview;
  locale: string;
  benchmarks: BenchmarkCluster[] | null;
  benchmarksLoading: boolean;
  benchmarksError: string | null;
  onRetryBenchmarks: () => void;
}

export interface ProjectContextData {
  projectId: string;
  locale: string;
  project: {
    id: string;
    name: string;
    domain: string;
  };
  urls: { done: number; total: number; failed: number };
  pdfs: { parsed: number; total: number; failed: number };
  tasks: {
    summary: {
      open_recommendations: number;
      high_priority_recommendations: number;
    };
  } | null;
  analytics: ProjectDashboardAnalytics | null;
  history: { points: HistoricalScorePoint[] } | null;
  pagesList: Array<{
    page_id: string;
    title: string | null;
    url: string;
    score: number | null;
    content_type?: string | null;
    open_recommendation_count: number;
  }>;
  loadingPages?: boolean;
  overallScore: number | null;
  scoredPagesCount: number;
  coveragePercent: number;
  onStartAnalysis?: () => void;
  starting?: boolean;
}

export interface BenchmarkContextData {
  clusterId: string;
  locale: string;
  analytics: BenchmarkClusterAnalytics;
  curriculumData: CurriculumMatrixResponse | null;
  loadingCurriculum: boolean;
  activeDiscipline: string;
  onSelectDiscipline: (discipline: string) => void;
  onTriggerAll?: () => void;
  isTriggeringAll?: boolean;
  onTriggerSingle?: (projectId: string) => void;
  startingProjectId?: string | null;
  onOpenEditScope?: (item: any) => void;
  onOpenEditSignal?: (item: any) => void;
}

export interface ProjectChangesContextData {
  projectId: string;
  locale: string;
  analytics: ProjectDashboardAnalytics | null;
  history: { points: HistoricalScorePoint[] } | null;
  tasks?: {
    summary: {
      open_recommendations: number;
      high_priority_recommendations: number;
    };
  } | null;
  pagesList: Array<{
    page_id: string;
    title: string | null;
    url: string;
    score: number | null;
    content_type?: string | null;
    open_recommendation_count: number;
  }>;
  benchmarkMode: "previous" | "baseline" | "all";
  onSetBenchmarkMode?: (mode: "previous" | "baseline" | "all") => void;
  onStartAnalysis?: () => void;
  starting?: boolean;
}

export interface DashboardContextMap {
  workspace: WorkspaceContextData;
  project: ProjectContextData;
  benchmark: BenchmarkContextData;
  project_changes: ProjectChangesContextData;
}
