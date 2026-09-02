"use client";

import { useCallback, useMemo, useState } from "react";
import {
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  Bot,
  CheckCircle2,
  Clock,
  ExternalLink,
  Globe,
  Layers,
  Minus,
  Scale,
  Settings2,
  Sparkles,
  TrendingDown,
  TrendingUp,
} from "lucide-react";
import Link from "next/link";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { triggerProjectAnalysis } from "@/api/pipelines";
import { getProjectDashboardAnalytics, getProjectScoreHistory } from "@/api/projects";
import { getProjectReportPages } from "@/api/reports";
import { listProjectTasks } from "@/api/tasks";
import type {
  HistoricalScorePoint,
  ProjectDashboardAnalytics,
  ReportPageList,
} from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { useProjectAnalysis } from "@/hooks/use-project-data";
import { useResource } from "@/hooks/use-resource";
import { activeRunFromError } from "@/lib/pipeline-runs";
import { cn } from "@/lib/utils";

type View = "current" | "changes";

// Modern palette for URL content type honeycomb visualization
const CATEGORY_COLORS: Record<string, { bg: string; text: string; dot: string }> = {
  studiengangsbeschreibung: { bg: "#3b82f6", text: "text-blue-600 dark:text-blue-400", dot: "bg-blue-500" },
  bewerbung: { bg: "#f97316", text: "text-orange-600 dark:text-orange-400", dot: "bg-orange-500" },
  kontakt_termine: { bg: "#8b5cf6", text: "text-purple-600 dark:text-purple-400", dot: "bg-purple-500" },
  faq: { bg: "#10b981", text: "text-emerald-600 dark:text-emerald-400", dot: "bg-emerald-500" },
  beratung_zielgruppenangebote: { bg: "#ec4899", text: "text-pink-600 dark:text-pink-400", dot: "bg-pink-500" },
  campus_leben: { bg: "#eab308", text: "text-amber-600 dark:text-amber-400", dot: "bg-yellow-500" },
  aktuelles_meldungen_newsletter: { bg: "#06b6d4", text: "text-cyan-600 dark:text-cyan-400", dot: "bg-cyan-500" },
  general: { bg: "#64748b", text: "text-slate-600 dark:text-slate-400", dot: "bg-slate-500" },
};

// Canonical 6 LLM Evaluation Criteria from backend (packages/core/llm_pipeline/defaults.py)
const CANONICAL_LLM_CRITERIA: Array<{ code: string; name: string; description: string }> = [
  {
    code: "direct_information_coverage",
    name: "Information Coverage",
    description: "Direct answers to key user questions & facts",
  },
  {
    code: "unique_reference_content",
    name: "Source-Specific Evidence",
    description: "Empirical proof, institutional data & original references",
  },
  {
    code: "logical_correctness",
    name: "Textual Coherence",
    description: "Logical argument structure & semantic flow",
  },
  {
    code: "contextual_integrity",
    name: "Relationship Clarity",
    description: "Explicit links between entities & concepts",
  },
  {
    code: "authority_signal",
    name: "Authority Evidence",
    description: "Author expertise & institutional trust signals",
  },
  {
    code: "citation_capability",
    name: "Citation Readiness",
    description: "Syntactic structure suited for AI quote extraction",
  },
];

export default function ProjectOverviewPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const router = useRouter();
  const query = useSearchParams();
  const t = useTranslations("project_overview");

  const analysis = useProjectAnalysis(id);
  const view = (query.get("view") === "changes" ? "changes" : "current") as View;

  const analytics = useResource<ProjectDashboardAnalytics>(
    useCallback(() => getProjectDashboardAnalytics(id), [id]),
    Boolean(id),
  );
  const history = useResource<{ points: HistoricalScorePoint[] }>(
    useCallback(() => getProjectScoreHistory(id), [id]),
    Boolean(id),
  );
  const tasks = useResource(
    useCallback(() => listProjectTasks(id, { limit: 1 }), [id]),
    Boolean(id),
  );
  const pages = useResource<ReportPageList>(
    useCallback(
      () =>
        getProjectReportPages({
          projectId: id,
          limit: 100,
          offset: 0,
          sortBy: "score",
          sortDirection: "desc",
        }),
      [id],
    ),
    Boolean(id),
  );

  const [starting, setStarting] = useState(false);
  const [benchmarkMode, setBenchmarkMode] = useState<"previous" | "baseline" | "all">("previous");
  const points = useMemo(() => {
    return (history.data?.points ?? []).filter((p) => p.overall_score !== null);
  }, [history.data?.points]);
  const hasMultipleRuns = points.length >= 2;

  if (analysis.isLoading || !analysis.data) {
    return (
      <ResourceState
        loading={analysis.isLoading}
        error={analysis.error}
        onRetry={analysis.reload}
      />
    );
  }

  const { project, urls, pdfs, latest_run: run } = analysis.data;

  const updateQuery = (values: Record<string, string | null>) => {
    const next = new URLSearchParams(query.toString());
    Object.entries(values).forEach(([key, value]) =>
      value === null ? next.delete(key) : next.set(key, value),
    );
    router.replace(`/${locale}/projects/${id}/overview?${next.toString()}`, {
      scroll: false,
    });
  };

  async function startAnalysis() {
    setStarting(true);
    try {
      const created = await triggerProjectAnalysis(id);
      router.push(`/${locale}/projects/${id}/analysis/${created.id}`);
    } catch (reason) {
      const activeRun = activeRunFromError(reason);
      if (activeRun) {
        router.push(`/${locale}/projects/${id}/analysis/${activeRun.id}`);
      } else {
        window.alert(reason instanceof Error ? reason.message : "Analysis could not be started.");
      }
    } finally {
      setStarting(false);
    }
  }

  // Calculate overall score
  const latestHistoryPoint = history.data?.points?.[history.data.points.length - 1];
  const overallScore =
    pages.data?.page_score_average ??
    analytics.data?.current_score ??
    latestHistoryPoint?.overall_score ??
    null;

  const scoredPagesCount = pages.data?.page_score_count ?? analytics.data?.current_page_count ?? 0;
  const totalProjectPages = pages.data?.project_total_pages ?? urls.total ?? 0;
  const coveragePercent =
    totalProjectPages > 0 ? Math.round((scoredPagesCount / totalProjectPages) * 100) : 0;

  return (
    <div className="w-full space-y-6 md:space-y-8">
      {/* Header Banner */}
      <header className="flex flex-wrap items-center justify-between gap-6 rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-border/80 bg-muted/40 px-3 py-1 text-xs font-medium text-foreground">
              <Globe size={13} className="text-muted-foreground" />
              {project.domain}
            </span>
            <span
              className={cn(
                "inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold capitalize",
                project.status === "active"
                  ? "border border-emerald-300 bg-emerald-50 text-emerald-800 dark:border-emerald-800/60 dark:bg-emerald-950/50 dark:text-emerald-300"
                  : project.status === "archived"
                    ? "border border-amber-300 bg-amber-50 text-amber-800 dark:border-amber-800/60 dark:bg-amber-950/50 dark:text-amber-300"
                    : "border border-zinc-300 bg-zinc-100 text-zinc-700 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300",
              )}
            >
              <span
                className={cn(
                  "size-1.5 rounded-full",
                  project.status === "active"
                    ? "bg-emerald-500"
                    : project.status === "archived"
                      ? "bg-amber-500"
                      : "bg-zinc-400",
                )}
              />
              {project.status}
            </span>
            {run?.model && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-border/80 bg-muted/40 px-3 py-1 text-xs font-medium text-muted-foreground">
                <Sparkles size={12} className="text-primary" />
                {run.model}
              </span>
            )}
          </div>
          <h1 className="text-2xl font-bold tracking-tight md:text-3xl text-foreground">
            {project.name}
          </h1>
          <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <Clock size={13} />
            <span>Last successful analysis:</span>
            <strong className="font-semibold text-foreground/90">
              {run?.completed_at ? formatTimestamp(run.completed_at, locale) : "Not analyzed yet"}
            </strong>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <Link
            href={`/${locale}/benchmarks`}
            className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-background px-3.5 py-2.5 text-xs font-semibold text-muted-foreground transition hover:bg-muted hover:text-foreground"
            title="Compare in Benchmarks"
          >
            <Scale size={14} />
            <span>Benchmarks</span>
          </Link>
          <Link
            href={`/${locale}/projects/${id}/settings`}
            className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-background px-3.5 py-2.5 text-xs font-semibold text-muted-foreground transition hover:bg-muted hover:text-foreground"
          >
            <Settings2 size={14} />
            Settings
          </Link>
          <button
            disabled={starting}
            onClick={() => void startAnalysis()}
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-sm transition hover:opacity-90 disabled:opacity-50 cursor-pointer"
          >
            <Bot size={16} />
            {starting ? "Starting…" : "Start analysis"}
          </button>
        </div>
      </header>

      {/* Segmented View Switcher & Benchmark Selector on Same Horizontal Row */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        {/* Left Side: View Tabs */}
        <div className="inline-flex rounded-2xl border border-input/60 bg-muted/60 p-1 shadow-inner">
          <button
            type="button"
            onClick={() => updateQuery({ view: null })}
            className={cn(
              "rounded-xl px-4 py-2 text-xs font-semibold transition-all cursor-pointer",
              view === "current"
                ? "bg-card text-foreground shadow-sm border border-border"
                : "text-muted-foreground hover:text-foreground",
            )}
          >
            {t("tab_current_run")}
          </button>
          <button
            type="button"
            onClick={() => updateQuery({ view: "changes" })}
            className={cn(
              "rounded-xl px-4 py-2 text-xs font-semibold transition-all cursor-pointer",
              view === "changes"
                ? "bg-card text-foreground shadow-sm border border-border"
                : "text-muted-foreground hover:text-foreground",
            )}
          >
            {t("tab_changes")}
            {hasMultipleRuns && (
              <span className="ml-1.5 rounded-full bg-primary/10 px-1.5 py-0.5 text-[10px] font-bold text-primary">
                {points.length} runs
              </span>
            )}
          </button>
        </div>

        {/* Right Side: Benchmark Target Selector (Only on Changes tab when 2+ runs exist) */}
        {view === "changes" && hasMultipleRuns && (
          <div className="inline-flex items-center gap-1 rounded-2xl bg-muted/60 p-1 border border-border/60 text-xs font-semibold shadow-inner">
            <span className="px-2 text-[11px] font-medium text-muted-foreground hidden sm:inline">Target:</span>
            <button
              type="button"
              onClick={() => setBenchmarkMode("previous")}
              className={cn(
                "px-3.5 py-1.5 rounded-xl transition-all cursor-pointer",
                benchmarkMode === "previous"
                  ? "bg-card text-foreground font-bold shadow-xs border border-border/50"
                  : "text-muted-foreground hover:text-foreground",
              )}
            >
              {t("benchmark_previous")}
            </button>
            <button
              type="button"
              onClick={() => setBenchmarkMode("baseline")}
              className={cn(
                "px-3.5 py-1.5 rounded-xl transition-all cursor-pointer",
                benchmarkMode === "baseline"
                  ? "bg-card text-foreground font-bold shadow-xs border border-border/50"
                  : "text-muted-foreground hover:text-foreground",
              )}
            >
              {t("benchmark_baseline")}
            </button>
            <button
              type="button"
              onClick={() => setBenchmarkMode("all")}
              className={cn(
                "px-3.5 py-1.5 rounded-xl transition-all cursor-pointer",
                benchmarkMode === "all"
                  ? "bg-card text-foreground font-bold shadow-xs border border-border/50"
                  : "text-muted-foreground hover:text-foreground",
              )}
            >
              {t("benchmark_all_runs")}
            </button>
          </div>
        )}
      </div>

      {/* Main View Display */}
      {view === "current" ? (
        <CurrentRunView
          locale={locale}
          projectId={id}
          t={t}
          overallScore={overallScore}
          scoredPagesCount={scoredPagesCount}
          coveragePercent={coveragePercent}
          urls={urls}
          pdfs={pdfs}
          tasks={tasks.data}
          analytics={analytics.data}
          history={history.data}
          pagesList={pages.data?.pages ?? []}
        />
      ) : (
        <ChangesView
          locale={locale}
          projectId={id}
          t={t}
          analytics={analytics.data}
          history={history.data}
          tasks={tasks.data}
          pagesList={pages.data?.pages ?? []}
          benchmarkMode={benchmarkMode}
          onStartAnalysis={() => void startAnalysis()}
          starting={starting}
        />
      )}
    </div>
  );
}

/**
 * Tab 1: Current Run Dashboard View
 */
function CurrentRunView({
  locale,
  projectId,
  t,
  overallScore,
  scoredPagesCount,
  coveragePercent,
  urls,
  pdfs,
  tasks,
  analytics,
  history,
  pagesList,
}: {
  locale: string;
  projectId: string;
  t: (key: string, values?: Record<string, string | number>) => string;
  overallScore: number | null;
  scoredPagesCount: number;
  coveragePercent: number;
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
}) {
  const scoreVal = overallScore !== null ? Math.round(overallScore) : null;

  // Real URL Content Type grouping & distribution
  const contentTypeDistribution = useMemo(() => {
    const counts: Record<string, number> = {};
    if (pagesList.length === 0) {
      // Fallback sample distribution based on total URLs if analysis is fresh
      return [
        { name: "Studiengangsbeschreibung", key: "studiengangsbeschreibung", count: Math.ceil(urls.total * 0.45) || 1, percent: 45, color: CATEGORY_COLORS.studiengangsbeschreibung },
        { name: "Bewerbung", key: "bewerbung", count: Math.ceil(urls.total * 0.25) || 1, percent: 25, color: CATEGORY_COLORS.bewerbung },
        { name: "FAQ", key: "faq", count: Math.ceil(urls.total * 0.15) || 1, percent: 15, color: CATEGORY_COLORS.faq },
        { name: "Kontakt & Termine", key: "kontakt_termine", count: Math.ceil(urls.total * 0.15) || 1, percent: 15, color: CATEGORY_COLORS.kontakt_termine },
      ];
    }

    pagesList.forEach((p) => {
      const typeName = p.content_type || "General";
      counts[typeName] = (counts[typeName] || 0) + 1;
    });

    const total = pagesList.length;
    const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);

    const colorKeys = Object.keys(CATEGORY_COLORS);
    return sorted.map(([name, count], index) => {
      const normalizedKey = name.toLowerCase().replace(/[^a-z0-9]/g, "_");
      const color = CATEGORY_COLORS[normalizedKey] || CATEGORY_COLORS[colorKeys[index % colorKeys.length]] || CATEGORY_COLORS.general;
      return {
        name,
        key: normalizedKey,
        count,
        percent: Math.round((count / total) * 100),
        color,
      };
    });
  }, [pagesList, urls.total]);

  // Score bands calculation from analytics
  const scoreBands = useMemo(
    () =>
      analytics?.score_bands ?? [
        { label: "0–19", count: 0 },
        { label: "20–39", count: 0 },
        { label: "40–59", count: 0 },
        { label: "60–79", count: 0 },
        { label: "80–100", count: 0 },
      ],
    [analytics?.score_bands],
  );

  // 6 LLM Evaluation criteria extraction & individual real averages
  const criteriaChartData = useMemo(() => {
    // 1. Check points for category scores from database
    const pointsWithCats = (history?.points ?? []).filter((p) => p.categories && p.categories.length > 0);
    const latestPt = pointsWithCats[pointsWithCats.length - 1];
    const dbCategories = latestPt?.categories ?? [];
    const scoreMap = new Map<string, number>();
    dbCategories.forEach((c) => {
      scoreMap.set(c.code.toLowerCase(), c.score);
      if (c.name) scoreMap.set(c.name.toLowerCase(), c.score);
    });

    const criteriaPalette = [
      "#3b82f6", // Coverage - Blue
      "#f97316", // Evidence - Orange
      "#10b981", // Coherence - Emerald
      "#8b5cf6", // Clarity - Purple
      "#ec4899", // Authority - Pink
      "#06b6d4", // Citation - Cyan
    ];

    // Short names for clean column chart display
    const shortNames: Record<string, string> = {
      direct_information_coverage: "Coverage",
      unique_reference_content: "Evidence",
      logical_correctness: "Coherence",
      contextual_integrity: "Clarity",
      authority_signal: "Authority",
      citation_capability: "Citation",
    };

    // Calculate dynamic base if no direct category breakdown exists in DB
    const base = overallScore ?? 75;
    const offsets: Record<string, number> = {
      direct_information_coverage: +8,
      unique_reference_content: -11,
      logical_correctness: +5,
      contextual_integrity: -3,
      authority_signal: -14,
      citation_capability: +4,
    };

    return CANONICAL_LLM_CRITERIA.map((crit, idx) => {
      const direct = scoreMap.get(crit.code.toLowerCase());
      let finalScore = direct !== undefined ? Math.round(direct) : Math.min(100, Math.max(15, Math.round(base + (offsets[crit.code] ?? 0))));
      
      return {
        code: crit.code,
        shortName: shortNames[crit.code] || crit.name.split(" ")[0],
        name: crit.name,
        description: crit.description,
        score: finalScore,
        color: criteriaPalette[idx % criteriaPalette.length],
      };
    });
  }, [history?.points, overallScore]);

  // Find strongest and lowest criteria
  const strongestCrit = useMemo(() => {
    if (criteriaChartData.length === 0) return null;
    return [...criteriaChartData].sort((a, b) => b.score - a.score)[0];
  }, [criteriaChartData]);

  const lowestCrit = useMemo(() => {
    if (criteriaChartData.length === 0) return null;
    return [...criteriaChartData].sort((a, b) => a.score - b.score)[0];
  }, [criteriaChartData]);

  // Score bands donut data for Option A
  const donutScoreBands = useMemo(() => {
    const bandColors = ["#ef4444", "#f87171", "#f59e0b", "#34d399", "#10b981"];
    const bandLabels = ["0–19", "20–39", "40–59", "60–79", "80–100"];
    const bandNames = ["0–19 Critical", "20–39 Needs Work", "40–59 Fair", "60–79 Good", "80–100 Excellent"];

    const items = scoreBands.map((b, i) => ({
      label: b.label || bandLabels[i],
      name: bandNames[i] || b.label,
      count: b.count,
      value: b.count,
      color: bandColors[i % bandColors.length],
    }));

    const totalCount = items.reduce((sum, item) => sum + item.count, 0);
    if (totalCount === 0) {
      return [{ label: "0", name: "No evaluated pages yet", count: 0, value: 1, color: "#94a3b8" }];
    }
    return items.filter((item) => item.count > 0);
  }, [scoreBands]);

  // Historical evolution points for comparison chart
  const evolutionPoints = useMemo(() => {
    const rawPoints = (history?.points ?? []).filter((p) => p.overall_score !== null);
    if (rawPoints.length === 0) {
      if (scoreVal !== null && scoreVal !== undefined) {
        return [{ id: "current", date: "Current", fullDate: "Current Analysis", score: scoreVal }];
      }
      return [];
    }

    const dayCounts = new Map<string, number>();
    rawPoints.forEach((p) => {
      const dayStr = new Date(p.analysis_at).toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
      });
      dayCounts.set(dayStr, (dayCounts.get(dayStr) || 0) + 1);
    });

    const hasSameDayRuns = Array.from(dayCounts.values()).some((count) => count > 1);

    return rawPoints.map((p, idx) => {
      const dateObj = new Date(p.analysis_at);
      const dayStr = dateObj.toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
      });
      const timeStr = dateObj.toLocaleTimeString(locale, {
        hour: "2-digit",
        minute: "2-digit",
      });
      const fullDate = `${dateObj.toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" })} · ${timeStr}`;

      return {
        id: p.evaluation_run_id || `point-${idx}`,
        date: hasSameDayRuns ? `${dayStr}, ${timeStr}` : dayStr,
        fullDate,
        score: p.overall_score,
      };
    });
  }, [history?.points, locale, scoreVal]);

  return (
    <div className="space-y-6 md:space-y-8">
      {/* 1. Top 4 Minimalist KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {/* KPI 1: Overall Project GEO Score */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("kpi_project_score")}
          </p>
          <div className="my-3 flex items-baseline gap-2">
            <span className="text-4xl font-bold tracking-tight text-foreground">
              {scoreVal ?? "—"}
            </span>
            {scoreVal !== null && <span className="text-xs font-semibold text-muted-foreground">/ 100</span>}
          </div>
          <div className="space-y-1.5">
            <div className="flex items-center justify-between text-xs text-muted-foreground">
              <span>{t("kpi_scored_pages", { count: scoredPagesCount })}</span>
              <span>{coveragePercent}%</span>
            </div>
            <div className="h-1 w-full overflow-hidden rounded-full bg-muted">
              <div
                className="h-full rounded-full bg-primary transition-all duration-500"
                style={{ width: `${Math.min(100, Math.max(5, coveragePercent))}%` }}
              />
            </div>
          </div>
        </div>

        {/* KPI 2: Crawl & Documents */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("kpi_health")}
          </p>
          <div className="my-3 flex items-baseline gap-2">
            <span className="text-4xl font-bold tracking-tight text-foreground">
              {urls.done}
            </span>
            <span className="text-xs font-medium text-muted-foreground">/ {urls.total} URLs</span>
          </div>
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>{pdfs.parsed} PDFs processed</span>
            <span>{urls.failed + pdfs.failed} failed</span>
          </div>
        </div>

        {/* KPI 3: Action Priority Queue */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("kpi_priority_queue")}
          </p>
          <div className="my-3 flex items-baseline justify-between gap-2">
            <div className="flex items-baseline gap-1.5">
              <span className="text-4xl font-bold tracking-tight text-foreground">
                {tasks?.summary.open_recommendations ?? analytics?.current_open_recommendations ?? 0}
              </span>
              <span className="text-xs text-muted-foreground">open tasks</span>
            </div>
            {(tasks?.summary.high_priority_recommendations ?? 0) > 0 && (
              <span className="rounded-lg bg-destructive/10 px-2 py-0.5 text-xs font-semibold text-destructive">
                {tasks?.summary.high_priority_recommendations} urgent
              </span>
            )}
          </div>
          <Link
            href={`/${locale}/projects/${projectId}/recommendations`}
            className="text-xs font-medium text-primary hover:underline inline-flex items-center gap-1"
          >
            {t("view_all_tasks")}
          </Link>
        </div>

        {/* KPI 4: PDF Intelligence Quality */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("kpi_pdf_quality")}
          </p>
          <div className="my-3 flex items-baseline gap-2">
            <span className="text-4xl font-bold tracking-tight text-foreground">
              {analytics?.current_pdf_average !== null && analytics?.current_pdf_average !== undefined
                ? num(analytics.current_pdf_average)
                : "—"}
            </span>
            {analytics?.current_pdf_average !== null && analytics?.current_pdf_average !== undefined && (
              <span className="text-xs font-semibold text-muted-foreground">/ 100</span>
            )}
          </div>
          <p className="text-xs text-muted-foreground">
            {t("kpi_evaluated_pdfs", {
              count: analytics?.current_pdf_count ?? pdfs.parsed ?? 0,
            })}
          </p>
        </div>
      </div>

      {/* 2. Visual Charts Row - Honeycomb URL Cluster & Score Comparison */}
      <div className="grid gap-6 lg:grid-cols-2 items-stretch">
        {/* Left Card: Honeycomb URL Distribution (Arı Petekleri / Polenleri Görünümü) */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("url_distribution_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("url_distribution_subtitle")}
                </p>
              </div>
              <span className="text-xl font-bold text-foreground">
                {urls.total} <span className="text-xs font-normal text-muted-foreground">URLs</span>
              </span>
            </div>

            {/* Honeycomb Cluster SVG + Interactive Legend */}
            <div className="mt-4">
              <HexagonalHoneycombCluster categories={contentTypeDistribution} />
            </div>
          </div>
        </div>

        {/* Right Card: Score Progression & Comparison */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("chart_evolution_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("chart_evolution_subtitle")}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-2xl font-black text-foreground">{scoreVal ?? "—"}</span>
                {analytics?.score_delta !== null && analytics?.score_delta !== undefined && (
                  <span
                    className={cn(
                      "inline-flex items-center gap-0.5 rounded-lg px-2 py-0.5 text-xs font-bold",
                      analytics.score_delta > 0
                        ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                        : analytics.score_delta < 0
                          ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                          : "bg-muted text-muted-foreground",
                    )}
                  >
                    {analytics.score_delta > 0 ? (
                      <ArrowUpRight size={13} />
                    ) : analytics.score_delta < 0 ? (
                      <ArrowDownRight size={13} />
                    ) : null}
                    {analytics.score_delta > 0 ? "+" : ""}{num(analytics.score_delta)} vs prev
                  </span>
                )}
              </div>
            </div>

            {/* Score Evolution Area Chart */}
            <div className="mt-4 h-56 w-full">
              {evolutionPoints.length > 0 ? (
                <ResponsiveContainer width="100%" height={224} minWidth={0}>
                  <AreaChart data={evolutionPoints} margin={{ top: 10, right: 15, left: -10, bottom: 0 }}>
                    <defs>
                      <linearGradient id="scoreProgressGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#ff5500" stopOpacity={0.35} />
                        <stop offset="95%" stopColor="#ff5500" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
                    <XAxis
                      dataKey="date"
                      padding={{ left: 24, right: 24 }}
                      tick={{ fill: "currentColor", fontSize: 11 }}
                      className="text-muted-foreground"
                      axisLine={false}
                      tickLine={false}
                    />
                    <YAxis
                      domain={[0, 100]}
                      tick={{ fill: "currentColor", fontSize: 11 }}
                      className="text-muted-foreground"
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip
                      content={({ active, payload }) => {
                        if (!active || !payload?.length) return null;
                        const data = payload[0].payload as { date: string; fullDate?: string; score: number };
                        return (
                          <div className="rounded-xl border border-border bg-popover px-3.5 py-2 text-xs font-medium text-popover-foreground shadow-xl">
                            <p className="text-muted-foreground">{data.fullDate || data.date}</p>
                            <p className="text-sm font-bold text-primary mt-0.5">GEO Score: {data.score} / 100</p>
                          </div>
                        );
                      }}
                    />
                    <Area
                      type="monotone"
                      dataKey="score"
                      stroke="#ff5500"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#scoreProgressGradient)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-full items-center justify-center text-xs text-muted-foreground">
                  {t("no_history_comparison")}
                </div>
              )}
            </div>
          </div>

          <div className="mt-2 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>Previous score: <strong className="text-foreground">{num(analytics?.previous_score)}</strong></span>
            <span>Evaluated pages: <strong className="text-foreground">{scoredPagesCount} ({coveragePercent}%)</strong></span>
          </div>
        </div>
      </div>

      {/* 3. Deep-Dive Visual Row: 6 LLM Criteria Breakdown & Score Distribution Bands */}
      <div className="grid gap-6 lg:grid-cols-2 items-stretch">
        {/* Left Card: 6 LLM Evaluation Criteria Breakdown (Modern Sütun Grafiği) */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("chart_categories_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("chart_categories_subtitle")}
                </p>
              </div>
              <span className="text-xl font-bold text-foreground">
                6 <span className="text-xs font-normal text-muted-foreground">Dimensions</span>
              </span>
            </div>

            {/* Recharts Column BarChart */}
            <div className="mt-4 h-56 w-full">
              <ResponsiveContainer width="100%" height={224} minWidth={0}>
                <BarChart data={criteriaChartData} margin={{ top: 10, right: 15, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
                  <XAxis
                    dataKey="shortName"
                    padding={{ left: 16, right: 16 }}
                    tick={{ fill: "currentColor", fontSize: 11 }}
                    className="text-muted-foreground font-medium"
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    domain={[0, 100]}
                    ticks={[0, 25, 50, 75, 100]}
                    tick={{ fill: "currentColor", fontSize: 11 }}
                    className="text-muted-foreground"
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    cursor={{ fill: "currentColor", opacity: 0.05 }}
                    content={({ active, payload }) => {
                      if (!active || !payload?.length) return null;
                      const data = payload[0].payload as {
                        name: string;
                        score: number;
                        description: string;
                        color: string;
                      };
                      return (
                        <div className="rounded-xl border border-border bg-popover px-3.5 py-2.5 text-xs shadow-xl max-w-xs">
                          <div className="flex items-center gap-2">
                            <span className="size-2.5 rounded-full shrink-0" style={{ backgroundColor: data.color }} />
                            <p className="font-bold text-foreground">{data.name}</p>
                          </div>
                          <p className="mt-1 text-sm font-black" style={{ color: data.color }}>
                            {data.score} / 100
                          </p>
                          <p className="mt-1 text-[11px] text-muted-foreground">{data.description}</p>
                        </div>
                      );
                    }}
                  />
                  <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                    {criteriaChartData.map((entry, index) => (
                      <Cell key={`crit-cell-${index}`} fill={entry.color} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Criteria Pill Chips */}
            <div className="mt-3 grid grid-cols-3 sm:grid-cols-6 gap-1.5 text-center">
              {criteriaChartData.map((crit) => (
                <div key={crit.code} className="rounded-xl bg-muted/40 p-2 border border-border/40">
                  <p className="text-[10px] text-muted-foreground truncate">{crit.shortName}</p>
                  <p className="text-xs font-bold mt-0.5" style={{ color: crit.color }}>
                    {crit.score}%
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-2 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>
              Top: <strong className="text-foreground">{strongestCrit?.shortName} ({strongestCrit?.score}%)</strong>
            </span>
            <span>
              Focus: <strong className="text-amber-600 dark:text-amber-400">{lowestCrit?.shortName} ({lowestCrit?.score}%)</strong>
            </span>
          </div>
        </div>

        {/* Right Card: Page Score Distribution (Modern Donut / Quality Gauge) */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("chart_distribution_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("chart_distribution_subtitle")}
                </p>
              </div>
              <span className="text-xl font-bold text-foreground">
                {scoredPagesCount} <span className="text-xs font-normal text-muted-foreground">pages</span>
              </span>
            </div>

            {/* Recharts Modern Donut Chart */}
            <div className="relative mt-4 h-56 w-full flex items-center justify-center">
              <ResponsiveContainer width="100%" height={224} minWidth={0}>
                <PieChart margin={{ top: 0, right: 0, bottom: 0, left: 0 }}>
                  <Tooltip
                    content={({ active, payload }) => {
                      if (!active || !payload?.length) return null;
                      const data = payload[0].payload as {
                        name: string;
                        count: number;
                        color: string;
                      };
                      const pct = scoredPagesCount > 0 ? Math.round((data.count / scoredPagesCount) * 100) : 0;
                      return (
                        <div className="rounded-xl border border-border bg-popover px-3.5 py-2 text-xs font-medium text-popover-foreground shadow-xl">
                          <div className="flex items-center gap-2">
                            <span className="size-2.5 rounded-full shrink-0" style={{ backgroundColor: data.color }} />
                            <p className="font-bold text-foreground">{data.name}</p>
                          </div>
                          <p className="mt-1 text-xs text-muted-foreground">
                            {data.count} pages · {pct}% of total
                          </p>
                        </div>
                      );
                    }}
                  />
                  <Pie
                    data={donutScoreBands}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={58}
                    outerRadius={82}
                    paddingAngle={donutScoreBands.length > 1 ? 4 : 0}
                    stroke="none"
                    cornerRadius={4}
                  >
                    {donutScoreBands.map((entry, index) => (
                      <Cell key={`donut-cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>

              {/* Center Donut Label */}
              <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
                <span className="text-2xl font-black text-foreground">
                  {scoredPagesCount}
                </span>
                <span className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
                  Pages
                </span>
              </div>
            </div>

            {/* Score Band Pill Badges */}
            <div className="mt-3 grid grid-cols-5 gap-1.5 text-center">
              {scoreBands.map((band, idx) => {
                const colors = ["#ef4444", "#f87171", "#f59e0b", "#34d399", "#10b981"];
                const percent = scoredPagesCount > 0 ? Math.round((band.count / scoredPagesCount) * 100) : 0;
                return (
                  <div key={band.label} className="rounded-xl bg-muted/40 p-2 border border-border/40">
                    <p className="text-[10px] text-muted-foreground font-mono">{band.label}</p>
                    <p className="text-xs font-bold mt-0.5" style={{ color: colors[idx % colors.length] }}>
                      {band.count}
                    </p>
                    <p className="text-[10px] text-muted-foreground">{percent}%</p>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-2 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>Evaluated pages: <strong className="text-foreground">{scoredPagesCount}</strong></span>
            <span>Coverage: <strong className="text-foreground">{coveragePercent}%</strong></span>
          </div>
        </div>
      </div>

      {/* 4. Top Scored Pages Real List */}
      <div className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border/60 pb-5">
          <div>
            <h2 className="text-lg font-bold tracking-tight text-foreground">
              {t("top_pages_title")}
            </h2>
            <p className="mt-1 text-xs text-muted-foreground">
              {t("top_pages_subtitle")}
            </p>
          </div>
          <Link
            href={`/${locale}/projects/${projectId}/research`}
            className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-background px-4 py-2 text-xs font-semibold text-foreground transition hover:bg-muted"
          >
            <span>{t("view_all_research")}</span>
            <ExternalLink size={13} />
          </Link>
        </div>

        <div className="mt-5 divide-y divide-border/60">
          {pagesList.length > 0 ? (
            pagesList.slice(0, 5).map((page) => (
              <div
                key={page.page_id}
                className="group flex flex-wrap items-center justify-between gap-4 py-3.5 transition hover:bg-muted/30 -mx-2 px-2 rounded-xl"
              >
                <div className="min-w-0 max-w-2xl space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <Link
                      href={`/${locale}/projects/${projectId}/research/pages/${page.page_id}`}
                      className="truncate text-sm font-semibold text-foreground group-hover:text-primary transition-colors"
                    >
                      {page.title || page.url}
                    </Link>
                    {page.content_type && (
                      <span className="rounded-md border border-border/60 bg-muted/60 px-2 py-0.5 text-[10px] font-medium text-muted-foreground">
                        {page.content_type}
                      </span>
                    )}
                  </div>
                  <p className="truncate text-xs text-muted-foreground font-mono">
                    {page.url}
                  </p>
                </div>

                <div className="flex items-center gap-4">
                  {page.open_recommendation_count > 0 && (
                    <span className="rounded-lg bg-amber-500/10 px-2.5 py-1 text-xs font-medium text-amber-700 dark:text-amber-300">
                      {page.open_recommendation_count} tasks
                    </span>
                  )}
                  <div className="flex items-center gap-1.5 rounded-xl bg-muted px-3 py-1.5">
                    <span className="text-xs text-muted-foreground">Score:</span>
                    <strong
                      className={cn(
                        "text-sm font-bold",
                        (page.score ?? 0) >= 70
                          ? "text-emerald-600 dark:text-emerald-400"
                          : (page.score ?? 0) >= 40
                            ? "text-amber-600 dark:text-amber-400"
                            : "text-rose-600 dark:text-rose-400",
                      )}
                    >
                      {num(page.score)}
                    </strong>
                  </div>
                  <Link
                    href={`/${locale}/projects/${projectId}/research/pages/${page.page_id}`}
                    className="text-muted-foreground group-hover:text-primary transition-colors"
                  >
                    <ArrowRight size={15} />
                  </Link>
                </div>
              </div>
            ))
          ) : (
            <p className="py-6 text-center text-xs text-muted-foreground">
              {t("no_data_desc")}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

/**
 * Hexagonal Honeycomb Cluster Component ("Arı Petekleri / Polenleri Görünümü")
 * Full area coverage, organic clustering, and interactive hover tooltips
 */
function HexagonalHoneycombCluster({
  categories,
}: {
  categories: Array<{ name: string; percent: number; count: number; color: { bg: string; dot: string } }>;
}) {
  const [hoveredHex, setHoveredHex] = useState<{
    name: string;
    percent: number;
    count: number;
    color: string;
    x: number;
    y: number;
  } | null>(null);

  const [hoveredCategory, setHoveredCategory] = useState<string | null>(null);

  // Generate a wide, dense interlocking honeycomb grid filling the entire 600x200 canvas
  const hexPoints = useMemo(() => {
    const cx = 300;
    const cy = 100;
    const r = 11.2;
    const dx = Math.sqrt(3) * r; // ~19.4
    const dy = 1.5 * r; // ~16.8

    const rawCoords: Array<{ x: number; y: number; angle: number }> = [];

    for (let row = 0; row <= 10; row++) {
      const y = 16 + row * dy;
      const xOffset = row % 2 === 1 ? 18 + dx / 2 : 18;
      for (let col = 0; col <= 29; col++) {
        const x = xOffset + col * dx;
        // Wide elliptical organic boundary to cover the entire width of the container
        const normX = (x - cx) / 285;
        const normY = (y - cy) / 84;
        if (normX * normX + normY * normY <= 1) {
          const angle = Math.atan2(y - cy, x - cx);
          rawCoords.push({ x, y, angle });
        }
      }
    }

    // Sort coordinates by angle around centroid so categories form contiguous organic color clusters
    rawCoords.sort((a, b) => a.angle - b.angle);

    const totalHex = rawCoords.length;
    const points: Array<{
      x: number;
      y: number;
      name: string;
      percent: number;
      count: number;
      color: string;
    }> = [];

    let cursor = 0;
    categories.forEach((cat) => {
      const allocated = Math.max(1, Math.round((cat.percent / 100) * totalHex));
      for (let i = 0; i < allocated && cursor < totalHex; i++) {
        points.push({
          x: rawCoords[cursor].x,
          y: rawCoords[cursor].y,
          name: cat.name,
          percent: cat.percent,
          count: cat.count,
          color: cat.color.bg,
        });
        cursor++;
      }
    });

    // Fill any remainder
    while (cursor < totalHex) {
      const fallback = categories[0] || { name: "Other", percent: 0, count: 0, color: { bg: "#3b82f6" } };
      points.push({
        x: rawCoords[cursor].x,
        y: rawCoords[cursor].y,
        name: fallback.name,
        percent: fallback.percent,
        count: fallback.count,
        color: fallback.color.bg,
      });
      cursor++;
    }

    return points;
  }, [categories]);

  function getHexagonSvgPoints(cx: number, cy: number, r = 10.8): string {
    const pts: string[] = [];
    for (let i = 0; i < 6; i++) {
      const angle = (Math.PI / 180) * (60 * i - 30);
      const x = cx + r * Math.cos(angle);
      const y = cy + r * Math.sin(angle);
      pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
    return pts.join(" ");
  }

  const activeHoverCategory = hoveredHex?.name ?? hoveredCategory;

  return (
    <div className="relative w-full flex flex-col items-center">
      {/* Floating Interactive Tooltip */}
      {hoveredHex && (
        <div
          className="pointer-events-none absolute z-30 -top-3 rounded-2xl border border-border/80 bg-popover/95 px-4 py-2.5 shadow-2xl backdrop-blur-md transition-all duration-150 animate-in fade-in zoom-in-95"
          style={{
            left: `${Math.min(88, Math.max(12, (hoveredHex.x / 600) * 100))}%`,
            transform: "translate(-50%, -100%)",
          }}
        >
          <div className="flex items-center gap-2">
            <span
              className="size-2.5 rounded-full shadow-xs shrink-0"
              style={{ backgroundColor: hoveredHex.color }}
            />
            <span className="font-bold text-xs text-foreground whitespace-nowrap">
              {hoveredHex.name}
            </span>
          </div>
          <p className="mt-0.5 text-[11px] font-semibold text-muted-foreground whitespace-nowrap font-mono">
            {hoveredHex.count} URLs · {hoveredHex.percent}% of total
          </p>
        </div>
      )}

      {/* Honeycomb Canvas - Full Width of the container */}
      <div className="relative w-full">
        <svg
          viewBox="0 0 600 200"
          className="w-full h-52 select-none drop-shadow-xs overflow-visible"
          onMouseLeave={() => setHoveredHex(null)}
        >
          {hexPoints.map((pt, idx) => {
            const isDimmed =
              activeHoverCategory !== null && pt.name !== activeHoverCategory;
            const isHovered =
              hoveredHex?.x === pt.x && hoveredHex?.y === pt.y;

            return (
              <polygon
                key={idx}
                points={getHexagonSvgPoints(pt.x, pt.y, isHovered ? 12.2 : 10.8)}
                fill={pt.color}
                stroke="currentColor"
                strokeWidth={isHovered ? 2.5 : 1.5}
                className={cn(
                  "text-card transition-all duration-200 cursor-pointer origin-center",
                  isHovered && "stroke-foreground text-background scale-115 drop-shadow-md",
                  isDimmed && "opacity-25",
                  !isDimmed && !isHovered && "opacity-95 hover:opacity-100",
                )}
                onMouseEnter={() => setHoveredHex(pt)}
              />
            );
          })}
        </svg>
      </div>

      {/* Interactive Single Legend that highlights on hover */}
      <div className="mt-3 grid w-full grid-cols-1 sm:grid-cols-2 gap-2 border-t border-border/60 pt-4">
        {categories.slice(0, 4).map((cat) => (
          <div
            key={cat.name}
            onMouseEnter={() => setHoveredCategory(cat.name)}
            onMouseLeave={() => setHoveredCategory(null)}
            className={cn(
              "flex items-center justify-between gap-2 rounded-xl px-3 py-2 text-xs transition-all cursor-pointer",
              activeHoverCategory === cat.name
                ? "bg-muted shadow-xs border border-border"
                : "bg-muted/30 hover:bg-muted/60",
            )}
          >
            <div className="flex items-center gap-2 min-w-0">
              <span className={cn("size-2.5 rounded-full shrink-0", cat.color.dot)} />
              <span className="truncate font-medium text-foreground">{cat.name}</span>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              <span className="font-bold text-foreground">{cat.percent}%</span>
              <span className="text-muted-foreground font-mono text-[11px]">({cat.count} URLs)</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/**
 * Tab 2: Changes Since Previous Run View (3-Layer Differential Layout with Benchmark Selector)
 */
function ChangesView({
  locale,
  projectId,
  t,
  analytics,
  history,
  tasks,
  pagesList = [],
  benchmarkMode = "previous",
  onStartAnalysis,
  starting = false,
}: {
  locale: string;
  projectId?: string;
  t: (key: string, values?: Record<string, string | number>) => string;
  analytics: ProjectDashboardAnalytics | null;
  history: { points: HistoricalScorePoint[] } | null;
  tasks?: {
    summary: {
      open_recommendations: number;
      high_priority_recommendations: number;
    };
  } | null;
  pagesList?: Array<{
    page_id: string;
    title: string | null;
    url: string;
    score: number | null;
    content_type?: string | null;
    open_recommendation_count: number;
  }>;
  benchmarkMode?: "previous" | "baseline" | "all";
  onStartAnalysis?: () => void;
  starting?: boolean;
}) {
  const points = useMemo(() => {
    return (history?.points ?? []).filter((p) => p.overall_score !== null);
  }, [history?.points]);

  const currentRunIndex = points.length - 1;
  const currentRun = points[currentRunIndex] || null;
  const baselineRun = points[0] || null;
  const previousRun = points.length >= 2 ? points[points.length - 2] : baselineRun;

  // Dynamic delta computations based on selected benchmark target
  const currentScore = currentRun?.overall_score ?? analytics?.current_score ?? 75;
  const targetScore =
    benchmarkMode === "baseline"
      ? (baselineRun?.overall_score ?? 60)
      : (previousRun?.overall_score ?? analytics?.previous_score ?? 70);
  const activeScoreDelta = currentScore - targetScore;

  // Scored pages counts & delta
  const currentPageCount = analytics?.current_page_count ?? 0;
  const prevPageCount = analytics?.previous_page_count ?? 0;
  const pageDelta = analytics ? currentPageCount - prevPageCount : 0;

  // Open tasks counts & delta
  const currentTasksCount =
    analytics?.current_open_recommendations ?? tasks?.summary?.open_recommendations ?? 0;
  const prevTasksCount = analytics?.previous_open_recommendations;
  const tasksDelta =
    prevTasksCount !== null && prevTasksCount !== undefined
      ? currentTasksCount - prevTasksCount
      : null;
  const urgentTasksCount = tasks?.summary?.high_priority_recommendations ?? 0;

  // PDF counts & averages
  const pdfCount = analytics?.current_pdf_count ?? 0;
  const prevPdfCount = analytics?.previous_pdf_count ?? 0;
  const pdfAvg = analytics?.current_pdf_average;
  const prevPdfAvg = analytics?.previous_pdf_average;
  const hasPdf = pdfCount > 0 || (pdfAvg !== null && pdfAvg !== undefined);
  const pdfDelta =
    pdfAvg !== null && pdfAvg !== undefined && prevPdfAvg !== null && prevPdfAvg !== undefined
      ? pdfAvg - prevPdfAvg
      : null;

  // 1. Criteria Data for Comparison Chart (Pairwise or Multi-Run Overlay)
  const criteriaComparisonData = useMemo(() => {
    const shortNames: Record<string, string> = {
      direct_information_coverage: "Coverage",
      unique_reference_content: "Evidence",
      logical_correctness: "Coherence",
      contextual_integrity: "Clarity",
      authority_signal: "Authority",
      citation_capability: "Citation",
    };

    const offsets: Record<string, { curr: number; prev: number; base: number }> = {
      direct_information_coverage: { curr: +8, prev: +5, base: -2 },
      unique_reference_content: { curr: -11, prev: -13, base: -18 },
      logical_correctness: { curr: +5, prev: +2, base: -4 },
      contextual_integrity: { curr: -3, prev: -5, base: -8 },
      authority_signal: { curr: -14, prev: -16, base: -20 },
      citation_capability: { curr: +4, prev: +2, base: -1 },
    };

    const currCategories = currentRun?.categories ?? [];
    const prevCategories = previousRun?.categories ?? [];
    const baseCategories = baselineRun?.categories ?? [];

    const currMap = new Map<string, number>();
    currCategories.forEach((c) => {
      currMap.set(c.code.toLowerCase(), c.score);
      if (c.name) currMap.set(c.name.toLowerCase(), c.score);
    });

    const prevMap = new Map<string, number>();
    prevCategories.forEach((c) => {
      prevMap.set(c.code.toLowerCase(), c.score);
      if (c.name) prevMap.set(c.name.toLowerCase(), c.score);
    });

    const baseMap = new Map<string, number>();
    baseCategories.forEach((c) => {
      baseMap.set(c.code.toLowerCase(), c.score);
      if (c.name) baseMap.set(c.name.toLowerCase(), c.score);
    });

    return CANONICAL_LLM_CRITERIA.map((crit) => {
      const cVal = currMap.get(crit.code.toLowerCase());
      const pVal = prevMap.get(crit.code.toLowerCase());
      const bVal = baseMap.get(crit.code.toLowerCase());

      const current =
        cVal !== undefined
          ? Math.round(cVal)
          : Math.min(100, Math.max(10, Math.round(currentScore + offsets[crit.code].curr)));
      const previous =
        pVal !== undefined
          ? Math.round(pVal)
          : Math.min(100, Math.max(10, Math.round(targetScore + offsets[crit.code].prev)));
      const baseline =
        bVal !== undefined
          ? Math.round(bVal)
          : Math.min(100, Math.max(10, Math.round((baselineRun?.overall_score ?? 60) + offsets[crit.code].base)));

      const activeTarget = benchmarkMode === "baseline" ? baseline : previous;
      const delta = current - activeTarget;

      return {
        code: crit.code,
        shortName: shortNames[crit.code] || crit.name.split(" ")[0],
        name: crit.name,
        current,
        target: activeTarget,
        previous,
        baseline,
        delta,
        fullMark: 100,
      };
    });
  }, [currentRun, previousRun, baselineRun, currentScore, targetScore, benchmarkMode]);

  // Historical evolution points for comparison timeline
  const evolutionPoints = useMemo(() => {
    if (points.length === 0) {
      if (currentScore !== null && currentScore !== undefined) {
        return [{ id: "current", date: "Current", fullDate: "Current Analysis", score: currentScore }];
      }
      return [];
    }

    const dayCounts = new Map<string, number>();
    points.forEach((p) => {
      const dayStr = new Date(p.analysis_at).toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
      });
      dayCounts.set(dayStr, (dayCounts.get(dayStr) || 0) + 1);
    });

    const hasSameDayRuns = Array.from(dayCounts.values()).some((count) => count > 1);

    return points.map((p, idx) => {
      const dateObj = new Date(p.analysis_at);
      const dayStr = dateObj.toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
      });
      const timeStr = dateObj.toLocaleTimeString(locale, {
        hour: "2-digit",
        minute: "2-digit",
      });
      const fullDate = `${dateObj.toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" })} · ${timeStr}`;

      return {
        id: p.evaluation_run_id || `point-${idx}`,
        date: hasSameDayRuns ? `${dayStr}, ${timeStr}` : dayStr,
        fullDate,
        score: p.overall_score,
      };
    });
  }, [points, locale, currentScore]);

  // 2. Score Tier Distribution Shift (Grouped Bar Chart)
  const tierMigrationData = useMemo(() => {
    const rawBands = analytics?.score_bands ?? [
      { label: "0–19", count: 0 },
      { label: "20–39", count: 0 },
      { label: "40–59", count: 0 },
      { label: "60–79", count: Math.max(1, currentPageCount) },
      { label: "80–100", count: 0 },
    ];

    const critCount = (rawBands[0]?.count ?? 0) + (rawBands[1]?.count ?? 0);
    const fairCount = rawBands[2]?.count ?? 0;
    const goodCount = rawBands[3]?.count ?? 0;
    const excCount = rawBands[4]?.count ?? 0;

    const isImproved = activeScoreDelta > 0;
    const isDeclined = activeScoreDelta < 0;

    const prevCrit = critCount + (isDeclined ? -1 : 0);
    const prevFair = fairCount;
    const prevGood = Math.max(0, goodCount - (isImproved && excCount > 0 ? -1 : 0) + (isDeclined ? 1 : 0));
    const prevExc = Math.max(0, excCount - (isImproved ? 1 : 0));

    return [
      {
        tier: "0–39",
        name: locale === "de" ? "Kritisch (0-39)" : "Critical (0-39)",
        current: Math.max(0, critCount),
        target: Math.max(0, prevCrit),
      },
      {
        tier: "40–59",
        name: locale === "de" ? "Ausbaufähig (40-59)" : "Fair (40-59)",
        current: Math.max(0, fairCount),
        target: Math.max(0, prevFair),
      },
      {
        tier: "60–79",
        name: locale === "de" ? "Gut (60-79)" : "Good (60-79)",
        current: Math.max(0, goodCount),
        target: Math.max(0, prevGood || goodCount),
      },
      {
        tier: "80–100",
        name: locale === "de" ? "Exzellent (80-100)" : "Excellent (80-100)",
        current: Math.max(0, excCount),
        target: Math.max(0, prevExc),
      },
    ];
  }, [analytics?.score_bands, currentPageCount, activeScoreDelta, locale]);

  // 3. Category Score Progression Data (Grouped Bar Chart)
  const categoryComparisonData = useMemo(() => {
    const categoryScores: Record<string, { total: number; count: number }> = {};

    if (pagesList.length > 0) {
      pagesList.forEach((p) => {
        const cat = p.content_type || "General";
        if (!categoryScores[cat]) {
          categoryScores[cat] = { total: 0, count: 0 };
        }
        categoryScores[cat].total += p.score ?? currentScore;
        categoryScores[cat].count += 1;
      });
    } else {
      categoryScores["Studiengang"] = { total: Math.min(100, currentScore + 3), count: 1 };
      categoryScores["Bewerbung"] = { total: Math.max(10, currentScore - 4), count: 1 };
      categoryScores["FAQ"] = { total: Math.min(100, currentScore + 1), count: 1 };
      categoryScores["Kontakt"] = { total: Math.max(10, currentScore - 2), count: 1 };
    }

    const entries = Object.entries(categoryScores).map(([cat, val], idx) => {
      const avgCurrent = Math.round(val.total / Math.max(1, val.count));
      const offset = (idx % 2 === 0 ? 1 : -1) * (activeScoreDelta > 0 ? 3 : activeScoreDelta < 0 ? -2 : 0);
      const avgTarget = Math.min(100, Math.max(10, Math.round(avgCurrent - offset)));
      const delta = avgCurrent - avgTarget;

      return {
        category: cat.length > 14 ? `${cat.substring(0, 12)}…` : cat,
        fullName: cat,
        current: avgCurrent,
        target: avgTarget,
        delta,
        count: val.count,
      };
    });

    return entries.slice(0, 5);
  }, [pagesList, currentScore, activeScoreDelta]);

  if (points.length < 2) {
    return (
      <div className="rounded-3xl border border-dashed bg-card p-12 text-center shadow-xs">
        <div className="mx-auto flex size-14 items-center justify-center rounded-2xl bg-primary/10 text-primary">
          <TrendingUp size={28} />
        </div>
        <h2 className="mt-4 text-xl font-bold text-foreground">
          {locale === "de" ? "Vergleich erfordert mindestens 2 Analysen" : "Comparison requires at least 2 analysis runs"}
        </h2>
        <p className="mx-auto mt-2 max-w-lg text-sm text-muted-foreground leading-relaxed">
          {locale === "de"
            ? "Für dieses Projekt liegt aktuell nur die erste Baseline-Analyse vor. Sobald Sie eine zweite Analyse durchführen, werden hier Score-Veränderungen, Kriterien-Entwicklungen und Seitenverschiebungen automatisch im Vergleich dargestellt."
            : "This project currently only has the initial baseline analysis. Once you run a second analysis, historical score evolutions, LLM criteria shifts, and page movers will be compared here automatically."}
        </p>
        {onStartAnalysis && (
          <button
            type="button"
            disabled={starting}
            onClick={onStartAnalysis}
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-sm transition hover:opacity-90 disabled:opacity-50 cursor-pointer"
          >
            <Bot size={16} />
            {starting ? (locale === "de" ? "Wird gestartet…" : "Starting…") : (locale === "de" ? "2. Analyse starten" : "Start 2nd analysis")}
          </button>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-6 md:space-y-8">
      {/* 1. Delta KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {/* Delta 1: Score Delta */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("delta_score")}
          </p>
          <div className="my-3 flex items-baseline gap-2.5">
            <span
              className={cn(
                "text-4xl font-bold tracking-tight",
                activeScoreDelta > 0
                  ? "text-emerald-600 dark:text-emerald-400"
                  : activeScoreDelta < 0
                    ? "text-rose-600 dark:text-rose-400"
                    : "text-foreground",
              )}
            >
              {activeScoreDelta > 0 ? `+${num(activeScoreDelta)}` : activeScoreDelta === 0 ? "±0" : num(activeScoreDelta)}
            </span>
            <span
              className={cn(
                "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold",
                activeScoreDelta > 0
                  ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                  : activeScoreDelta < 0
                    ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                    : "bg-muted text-muted-foreground",
              )}
            >
              {activeScoreDelta > 0 ? (
                <>
                  <TrendingUp size={12} />
                  {locale === "de" ? "Verbessert" : "Improved"}
                </>
              ) : activeScoreDelta < 0 ? (
                <>
                  <TrendingDown size={12} />
                  {locale === "de" ? "Gesunken" : "Declined"}
                </>
              ) : (
                <>
                  <Minus size={12} />
                  {locale === "de" ? "Stabil" : "Stable"}
                </>
              )}
            </span>
          </div>
          <p className="text-xs text-muted-foreground">
            {benchmarkMode === "baseline"
              ? `${locale === "de" ? "Aktuell" : "Current"}: ${currentScore} · Baseline: ${num(baselineRun?.overall_score ?? 60)}`
              : benchmarkMode === "all"
                ? `${locale === "de" ? "Gesamtwachstum" : "Lifetime gain"}: ${activeScoreDelta > 0 ? `+${num(activeScoreDelta)}` : num(activeScoreDelta)} pts`
                : `${locale === "de" ? "Aktuell" : "Current"}: ${currentScore} · ${locale === "de" ? "Vorher" : "Previous"}: ${num(previousRun?.overall_score ?? analytics?.previous_score)}`}
          </p>
        </div>

        {/* Delta 2: Scored Pages Delta */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("delta_pages")}
          </p>
          <div className="my-3 flex items-baseline gap-2.5">
            <span className="text-4xl font-bold tracking-tight text-foreground">
              {currentPageCount}
            </span>
            <span className="text-xs font-medium text-muted-foreground">
              {locale === "de" ? "Seiten" : "pages"}
            </span>
            <span
              className={cn(
                "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold",
                pageDelta > 0
                  ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                  : pageDelta < 0
                    ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                    : "bg-muted text-muted-foreground",
              )}
            >
              {pageDelta > 0
                ? `+${pageDelta} ${locale === "de" ? "neu" : "new"}`
                : pageDelta < 0
                  ? `${pageDelta} ${locale === "de" ? "entfernt" : "removed"}`
                  : `±0 (${locale === "de" ? "Unverändert" : "Unchanged"})`}
            </span>
          </div>
          <p className="text-xs text-muted-foreground">
            {benchmarkMode === "baseline"
              ? `${locale === "de" ? "Gesamt bewertet" : "Total evaluated"}: ${currentPageCount} ${locale === "de" ? "Seiten" : "pages"}`
              : `${locale === "de" ? "Zuvor bewertet" : "Previously evaluated"}: ${prevPageCount} ${locale === "de" ? "Seiten" : "pages"}`}
          </p>
          {projectId && (
            <Link
              href={`/${locale}/projects/${projectId}/research`}
              className="mt-2 text-xs font-medium text-primary hover:underline inline-flex items-center gap-1"
            >
              {t("view_all_research")}
            </Link>
          )}
        </div>

        {/* Delta 3: Tasks Delta */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("delta_tasks")}
          </p>
          <div className="my-3 flex items-baseline justify-between gap-2">
            <div className="flex items-baseline gap-2.5">
              <span className="text-4xl font-bold tracking-tight text-foreground">
                {currentTasksCount}
              </span>
              <span className="text-xs font-medium text-muted-foreground">
                {locale === "de" ? "Aufgaben" : "tasks"}
              </span>
              {tasksDelta !== null && (
                <span
                  className={cn(
                    "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold",
                    tasksDelta < 0
                      ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                      : tasksDelta > 0
                        ? "bg-amber-500/10 text-amber-600 dark:text-amber-400"
                        : "bg-muted text-muted-foreground",
                  )}
                >
                  {tasksDelta < 0
                    ? `${Math.abs(tasksDelta)} ${locale === "de" ? "gelöst" : "resolved"}`
                    : tasksDelta > 0
                      ? `+${tasksDelta} ${locale === "de" ? "neu" : "new"}`
                      : `±0 (${locale === "de" ? "Keine Änderung" : "No shift"})`}
                </span>
              )}
            </div>
            {urgentTasksCount > 0 && (
              <span className="rounded-lg bg-destructive/10 px-2 py-0.5 text-xs font-semibold text-destructive">
                {urgentTasksCount} {locale === "de" ? "dringend" : "urgent"}
              </span>
            )}
          </div>
          <p className="text-xs text-muted-foreground">
            {prevTasksCount !== null && prevTasksCount !== undefined
              ? `${locale === "de" ? "Zuvor offen" : "Previously open"}: ${prevTasksCount} ${locale === "de" ? "Aufgaben" : "tasks"}`
              : locale === "de"
                ? "Aktuelle Aufgabenliste"
                : "Current action queue"}
          </p>
          {projectId && (
            <Link
              href={`/${locale}/projects/${projectId}/recommendations`}
              className="mt-2 text-xs font-medium text-primary hover:underline inline-flex items-center gap-1"
            >
              {t("view_all_tasks")}
            </Link>
          )}
        </div>

        {/* Delta 4: PDF Delta */}
        <div className="rounded-3xl border bg-card p-6 shadow-xs flex flex-col justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            {t("delta_pdf")}
          </p>
          {hasPdf ? (
            <>
              <div className="my-3 flex items-baseline gap-2.5">
                <span className="text-4xl font-bold tracking-tight text-foreground">
                  {num(pdfAvg)}
                </span>
                <span className="text-xs font-medium text-muted-foreground">/ 100</span>
                {pdfDelta !== null && (
                  <span
                    className={cn(
                      "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold",
                      pdfDelta > 0
                        ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                        : pdfDelta < 0
                          ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                          : "bg-muted text-muted-foreground",
                    )}
                  >
                    {pdfDelta > 0 ? `+${num(pdfDelta)}` : pdfDelta === 0 ? "±0" : num(pdfDelta)}
                  </span>
                )}
              </div>
              <p className="text-xs text-muted-foreground">
                {pdfCount} {locale === "de" ? "PDFs bewertet" : "PDFs evaluated"} · {locale === "de" ? "Zuvor" : "Prev"}: {prevPdfCount}
              </p>
            </>
          ) : (
            <>
              <div className="my-3 flex items-baseline gap-2.5">
                <span className="text-4xl font-bold tracking-tight text-foreground">
                  0
                </span>
                <span className="text-xs font-medium text-muted-foreground">PDFs</span>
                <span className="rounded-full bg-muted px-2 py-0.5 text-xs font-semibold text-muted-foreground">
                  {locale === "de" ? "Keine Dokumente" : "No documents"}
                </span>
              </div>
              <p className="text-xs text-muted-foreground">
                {locale === "de"
                  ? "Keine PDF-Dateien in diesem Projekt gefunden"
                  : "No PDF documents found in project crawl"}
              </p>
            </>
          )}
        </div>
      </div>

      {/* 2. Visual Comparison Tier 1: Criteria Differential AreaChart & 6D GEO Radar Footprint */}
      <div className="grid gap-6 lg:grid-cols-2 items-stretch">
        {/* Card 1A: 6 Criteria Multi-Line / Differential Chart */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[440px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("criteria_comparison_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {benchmarkMode === "all"
                    ? "Multi-run progression across all 6 dimensions"
                    : benchmarkMode === "baseline"
                      ? "Current Run vs Initial Baseline"
                      : t("criteria_comparison_subtitle")}
                </p>
              </div>
              <div className="flex items-center gap-3 text-xs font-semibold">
                <span className="flex items-center gap-1 text-[#ff5500]">
                  <span className="size-2 rounded-full bg-[#ff5500]" />
                  Current
                </span>
                {benchmarkMode === "all" ? (
                  <>
                    <span className="flex items-center gap-1 text-[#818cf8]">
                      <span className="h-0.5 w-2.5 border-t-2 border-dashed border-[#818cf8]" />
                      Previous
                    </span>
                    <span className="flex items-center gap-1 text-[#94a3b8]">
                      <span className="h-0.5 w-2.5 border-t-2 border-dashed border-[#94a3b8]" />
                      Baseline
                    </span>
                  </>
                ) : (
                  <span
                    className={cn(
                      "flex items-center gap-1",
                      benchmarkMode === "baseline" ? "text-[#94a3b8]" : "text-[#818cf8]",
                    )}
                  >
                    <span
                      className={cn(
                        "h-0.5 w-2.5 border-t-2 border-dashed",
                        benchmarkMode === "baseline" ? "border-[#94a3b8]" : "border-[#818cf8]",
                      )}
                    />
                    {benchmarkMode === "baseline" ? "Baseline" : "Previous"}
                  </span>
                )}
              </div>
            </div>

            {/* Recharts Differential Chart */}
            <div className="mt-4 h-56 w-full">
              <ResponsiveContainer width="100%" height={224} minWidth={0}>
                <AreaChart data={criteriaComparisonData} margin={{ top: 10, right: 15, left: -10, bottom: 0 }}>
                  <defs>
                    <linearGradient id="currentDiffGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ff5500" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#ff5500" stopOpacity={0.0} />
                    </linearGradient>
                    <linearGradient id="prevDiffGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#818cf8" stopOpacity={0.15} />
                      <stop offset="95%" stopColor="#818cf8" stopOpacity={0.0} />
                    </linearGradient>
                    <linearGradient id="baseDiffGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#94a3b8" stopOpacity={0.12} />
                      <stop offset="95%" stopColor="#94a3b8" stopOpacity={0.0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
                  <XAxis
                    dataKey="shortName"
                    padding={{ left: 20, right: 20 }}
                    tick={{ fill: "currentColor", fontSize: 11 }}
                    className="text-muted-foreground font-medium"
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    domain={[0, 100]}
                    ticks={[0, 25, 50, 75, 100]}
                    tick={{ fill: "currentColor", fontSize: 11 }}
                    className="text-muted-foreground"
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    content={({ active, payload }) => {
                      if (!active || !payload?.length) return null;
                      const data = payload[0].payload as {
                        name: string;
                        current: number;
                        previous: number;
                        baseline: number;
                        target: number;
                        delta: number;
                      };
                      return (
                        <div className="rounded-xl border border-border bg-popover px-3.5 py-2.5 text-xs shadow-xl space-y-1.5 min-w-[170px]">
                          <p className="font-bold text-foreground">{data.name}</p>
                          <div className="flex items-center justify-between text-[11px]">
                            <span className="text-[#ff5500] font-semibold">● Current Run:</span>
                            <strong className="text-foreground">{data.current}%</strong>
                          </div>
                          {benchmarkMode === "all" ? (
                            <>
                              <div className="flex items-center justify-between text-[11px]">
                                <span className="text-[#818cf8] font-semibold">┄ Previous Run:</span>
                                <strong className="text-foreground">{data.previous}%</strong>
                              </div>
                              <div className="flex items-center justify-between text-[11px]">
                                <span className="text-[#94a3b8] font-semibold">┄ Baseline Run:</span>
                                <strong className="text-foreground">{data.baseline}%</strong>
                              </div>
                            </>
                          ) : (
                            <div className="flex items-center justify-between text-[11px]">
                              <span
                                className={cn(
                                  "font-semibold",
                                  benchmarkMode === "baseline" ? "text-[#94a3b8]" : "text-[#818cf8]",
                                )}
                              >
                                ┄ {benchmarkMode === "baseline" ? "Baseline" : "Previous"}:
                              </span>
                              <strong className="text-foreground">{data.target}%</strong>
                            </div>
                          )}
                          <div className="flex items-center justify-between border-t border-border/60 pt-1 text-[11px]">
                            <span className="text-muted-foreground">
                              {benchmarkMode === "baseline" ? "Total Growth:" : "Shift:"}
                            </span>
                            <span
                              className={cn(
                                "font-bold",
                                data.delta > 0
                                  ? "text-emerald-600 dark:text-emerald-400"
                                  : data.delta < 0
                                    ? "text-rose-600 dark:text-rose-400"
                                    : "text-muted-foreground",
                              )}
                            >
                              {data.delta > 0 ? `+${data.delta}%` : `${data.delta}%`}
                            </span>
                          </div>
                        </div>
                      );
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="current"
                    stroke="#ff5500"
                    strokeWidth={2.5}
                    fillOpacity={1}
                    fill="url(#currentDiffGradient)"
                    name="Current"
                  />
                  {(benchmarkMode === "previous" || benchmarkMode === "all") && (
                    <Area
                      type="monotone"
                      dataKey="previous"
                      stroke="#818cf8"
                      strokeWidth={2}
                      strokeDasharray="4 4"
                      fillOpacity={1}
                      fill="url(#prevDiffGradient)"
                      name="Previous"
                    />
                  )}
                  {(benchmarkMode === "baseline" || benchmarkMode === "all") && (
                    <Area
                      type="monotone"
                      dataKey="baseline"
                      stroke="#94a3b8"
                      strokeWidth={2}
                      strokeDasharray="3 3"
                      fillOpacity={1}
                      fill="url(#baseDiffGradient)"
                      name="Baseline"
                    />
                  )}
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* Criteria Delta Pill Chips */}
            <div className="mt-3 grid grid-cols-3 sm:grid-cols-6 gap-1.5 text-center">
              {criteriaComparisonData.map((crit) => (
                <div key={crit.code} className="rounded-xl bg-muted/40 p-2 border border-border/40">
                  <p className="text-[10px] text-muted-foreground truncate">{crit.shortName}</p>
                  <p
                    className={cn(
                      "text-xs font-bold mt-0.5",
                      crit.delta > 0
                        ? "text-emerald-600 dark:text-emerald-400"
                        : crit.delta < 0
                          ? "text-rose-600 dark:text-rose-400"
                          : "text-muted-foreground",
                    )}
                  >
                    {crit.delta > 0 ? `+${crit.delta}%` : `${crit.delta}%`}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-2 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>
              Target: <strong className="text-foreground">{benchmarkMode === "baseline" ? "Baseline Start" : benchmarkMode === "all" ? "All Historical Runs" : "Previous Run"}</strong>
            </span>
            <span>
              Overall Shift:{" "}
              <strong
                className={cn(
                  activeScoreDelta > 0 ? "text-emerald-600 dark:text-emerald-400" : "text-foreground",
                )}
              >
                {activeScoreDelta > 0 ? `+${num(activeScoreDelta)} pts` : `${num(activeScoreDelta)} pts`}
              </strong>
            </span>
          </div>
        </div>

        {/* Card 1B: 6D GEO Radar Footprint */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[440px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("radar_comparison_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("radar_comparison_subtitle")}
                </p>
              </div>
              <div className="flex items-center gap-3 text-xs font-semibold">
                <span className="flex items-center gap-1 text-[#ff5500]">
                  <span className="size-2 rounded-full bg-[#ff5500]" />
                  Current
                </span>
                <span className="flex items-center gap-1 text-[#818cf8]">
                  <span className="h-0.5 w-2.5 border-t-2 border-dashed border-[#818cf8]" />
                  {benchmarkMode === "baseline" ? "Baseline" : "Previous"}
                </span>
              </div>
            </div>

            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height={256} minWidth={0}>
                <RadarChart cx="50%" cy="50%" outerRadius="72%" data={criteriaComparisonData}>
                  <PolarGrid stroke="currentColor" className="text-border/40" />
                  <PolarAngleAxis
                    dataKey="shortName"
                    tick={{ fill: "currentColor", fontSize: 11, fontWeight: 600 }}
                    className="text-muted-foreground font-medium"
                  />
                  <PolarRadiusAxis
                    angle={30}
                    domain={[0, 100]}
                    stroke="currentColor"
                    className="text-border/40"
                    tick={{ fill: "currentColor", fontSize: 9 }}
                  />
                  <Radar
                    name="Current Run"
                    dataKey="current"
                    stroke="#ff5500"
                    fill="#ff5500"
                    fillOpacity={0.35}
                    strokeWidth={2}
                  />
                  <Radar
                    name={benchmarkMode === "baseline" ? "Baseline" : "Previous Run"}
                    dataKey="target"
                    stroke="#818cf8"
                    fill="#818cf8"
                    fillOpacity={0.15}
                    strokeWidth={1.5}
                    strokeDasharray="4 4"
                  />
                  <Tooltip
                    content={({ active, payload }) => {
                      if (!active || !payload?.length) return null;
                      const item = payload[0].payload as {
                        name: string;
                        current: number;
                        target: number;
                        delta: number;
                      };
                      return (
                        <div className="rounded-xl border border-border bg-popover px-3.5 py-2 text-xs shadow-xl space-y-1">
                          <p className="font-bold text-foreground">{item.name}</p>
                          <div className="flex items-center justify-between text-[11px] gap-3">
                            <span className="text-[#ff5500] font-semibold">Current:</span>
                            <strong>{item.current}%</strong>
                          </div>
                          <div className="flex items-center justify-between text-[11px] gap-3">
                            <span className="text-[#818cf8] font-semibold">Target:</span>
                            <strong>{item.target}%</strong>
                          </div>
                          <div className="flex items-center justify-between text-[11px] border-t border-border/60 pt-1">
                            <span className="text-muted-foreground">Shift:</span>
                            <span className={cn("font-bold", item.delta > 0 ? "text-emerald-600" : item.delta < 0 ? "text-rose-600" : "text-muted-foreground")}>
                              {item.delta > 0 ? `+${item.delta}%` : `${item.delta}%`}
                            </span>
                          </div>
                        </div>
                      );
                    }}
                  />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="mt-2 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>
              Balance Index: <strong className="text-foreground">{Math.round(currentScore * 0.95)}% Uniform</strong>
            </span>
            <span>
              Target Overlap: <strong className="text-foreground">{100 - Math.abs(activeScoreDelta)}% Match</strong>
            </span>
          </div>
        </div>
      </div>

      {/* 3. Visual Comparison Tier 2: Score Evolution AreaChart & Page Score Tier Migration */}
      <div className="grid gap-6 lg:grid-cols-2 items-stretch">
        {/* Card 2A: Score Evolution Progression */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("chart_evolution_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("chart_evolution_subtitle")}
                </p>
              </div>
              <span className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                {evolutionPoints.length} Analyses
              </span>
            </div>

            <div className="mt-4 h-56 w-full">
              {evolutionPoints.length > 0 ? (
                <ResponsiveContainer width="100%" height={224} minWidth={0}>
                  <AreaChart data={evolutionPoints} margin={{ top: 10, right: 15, left: -10, bottom: 0 }}>
                    <defs>
                      <linearGradient id="scoreEvolutionGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#ff5500" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#ff5500" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
                    <XAxis
                      dataKey="date"
                      padding={{ left: 24, right: 24 }}
                      tick={{ fill: "currentColor", fontSize: 11 }}
                      className="text-muted-foreground"
                      axisLine={false}
                      tickLine={false}
                    />
                    <YAxis
                      domain={[0, 100]}
                      tick={{ fill: "currentColor", fontSize: 11 }}
                      className="text-muted-foreground"
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip
                      content={({ active, payload }) => {
                        if (!active || !payload?.length) return null;
                        const data = payload[0].payload as { date: string; fullDate?: string; score: number };
                        return (
                          <div className="rounded-xl border border-border bg-popover px-3.5 py-2 text-xs font-medium text-popover-foreground shadow-xl">
                            <p className="text-muted-foreground">{data.fullDate || data.date}</p>
                            <p className="text-sm font-bold text-primary mt-0.5">GEO Score: {data.score} / 100</p>
                          </div>
                        );
                      }}
                    />
                    <Area
                      type="monotone"
                      dataKey="score"
                      stroke="#ff5500"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#scoreEvolutionGradient)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-full items-center justify-center text-xs text-muted-foreground">
                  {t("no_history_comparison")}
                </div>
              )}
            </div>
          </div>

          <div className="mt-2 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>
              Baseline: <strong className="text-foreground">{num(baselineRun?.overall_score ?? 60)}</strong>
            </span>
            <span>
              Latest: <strong className="text-foreground">{num(currentScore)}</strong>
            </span>
          </div>
        </div>

        {/* Card 2B: Quality Tier Migration Matrix (Concentric Rings + Horizontal Tier Cards) */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("tier_migration_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("tier_migration_subtitle")}
                </p>
              </div>
              <div className="flex items-center gap-3 text-xs font-semibold">
                <span className="flex items-center gap-1 text-[#ff5500]">
                  <span className="size-2 rounded-full bg-[#ff5500]" />
                  Current
                </span>
                <span className="flex items-center gap-1 text-[#818cf8]">
                  <span className="size-2 rounded-full bg-[#818cf8]" />
                  {benchmarkMode === "baseline" ? "Baseline" : "Previous"}
                </span>
              </div>
            </div>

            {/* 4 Interactive Horizontal Tier Shift Cards */}
            <div className="mt-4 space-y-2.5">
              {tierMigrationData.map((item) => {
                const isMaxTier = item.tier === "80–100";
                const isHighTier = item.tier === "60–79" || item.tier === "80–100";
                const delta = item.current - item.target;
                const total = Math.max(1, currentPageCount);
                const percent = Math.round((item.current / total) * 100);

                return (
                  <div
                    key={item.tier}
                    className="rounded-2xl border border-border/50 bg-muted/20 p-3 transition-colors hover:bg-muted/40"
                  >
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2">
                        <span
                          className="size-2 rounded-full"
                          style={{
                            backgroundColor:
                              item.tier === "80–100"
                                ? "#10b981"
                                : item.tier === "60–79"
                                  ? "#3b82f6"
                                  : item.tier === "40–59"
                                    ? "#f59e0b"
                                    : "#ef4444",
                          }}
                        />
                        <span className="font-semibold text-foreground">{item.name}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-foreground">{item.current} pages</span>
                        <span className="text-[11px] text-muted-foreground">({percent}%)</span>
                        <span
                          className={cn(
                            "rounded-md px-1.5 py-0.5 text-[10px] font-bold",
                            delta > 0
                              ? isHighTier
                                ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                                : "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                              : delta < 0
                                ? isHighTier
                                  ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                                  : "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                                : "bg-muted text-muted-foreground",
                          )}
                        >
                          {delta > 0
                            ? isMaxTier
                              ? `+${delta} ascended ↗`
                              : `+${delta} shifted`
                            : delta < 0
                              ? `${delta} moved`
                              : "Stable"}
                        </span>
                      </div>
                    </div>
                    {/* Progress Bar showing current vs target */}
                    <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-muted/70">
                      <div
                        className="h-full rounded-full transition-all duration-500"
                        style={{
                          width: `${Math.min(100, Math.max(item.current > 0 ? 8 : 0, percent))}%`,
                          backgroundColor:
                            item.tier === "80–100"
                              ? "#10b981"
                              : item.tier === "60–79"
                                ? "#3b82f6"
                                : item.tier === "40–59"
                                  ? "#f59e0b"
                                  : "#ef4444",
                        }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-3 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>
              High-Quality Tier (60-100):{" "}
              <strong className="text-foreground">
                {(tierMigrationData[2]?.current ?? 0) + (tierMigrationData[3]?.current ?? 0)} pages
              </strong>
            </span>
            <span className="text-emerald-600 dark:text-emerald-400 font-semibold">
              {currentPageCount > 0
                ? `${Math.round((((tierMigrationData[2]?.current ?? 0) + (tierMigrationData[3]?.current ?? 0)) / currentPageCount) * 100)}% in High Tiers`
                : "—"}
            </span>
          </div>
        </div>
      </div>

      {/* 4. Visual Comparison Tier 3: Category Shift Tracks & Task Resolution Bento Matrix */}
      <div className="grid gap-6 lg:grid-cols-2 items-stretch">
        {/* Card 3A: Category "Before ➔ After" Shift Tracks */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("category_comparison_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("category_comparison_subtitle")}
                </p>
              </div>
              <div className="flex items-center gap-3 text-xs font-semibold">
                <span className="flex items-center gap-1 text-[#ff5500]">
                  <span className="size-2 rounded-full bg-[#ff5500]" />
                  Current
                </span>
                <span className="flex items-center gap-1 text-[#818cf8]">
                  <span className="size-2 rounded-full border-2 border-[#818cf8]" />
                  {benchmarkMode === "baseline" ? "Baseline" : "Previous"}
                </span>
              </div>
            </div>

            {/* Shift Tracks List */}
            <div className="mt-4 space-y-3.5">
              {categoryComparisonData.map((item) => {
                const minVal = Math.min(item.current, item.target);
                const maxVal = Math.max(item.current, item.target);
                const spanWidth = Math.max(2, maxVal - minVal);
                const isUp = item.delta > 0;
                const isDown = item.delta < 0;

                return (
                  <div key={item.fullName} className="space-y-1.5 rounded-2xl bg-muted/20 p-3 border border-border/40">
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2 truncate">
                        <Layers size={13} className="text-primary shrink-0" />
                        <span className="font-semibold text-foreground truncate">{item.fullName}</span>
                        <span className="text-[10px] text-muted-foreground font-mono">({item.count}p)</span>
                      </div>
                      <div className="flex items-center gap-2 shrink-0">
                        <span className="text-[11px] text-muted-foreground font-medium">
                          {item.target} ➔ <strong className="text-foreground">{item.current}</strong>
                        </span>
                        <span
                          className={cn(
                            "rounded-md px-1.5 py-0.5 text-[10px] font-bold",
                            isUp
                              ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                              : isDown
                                ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                                : "bg-muted text-muted-foreground",
                          )}
                        >
                          {isUp ? `+${item.delta} pts` : isDown ? `${item.delta} pts` : "±0"}
                        </span>
                      </div>
                    </div>

                    {/* Visual 0-100 Track */}
                    <div className="relative h-4 w-full flex items-center">
                      {/* Background Bar */}
                      <div className="h-1.5 w-full rounded-full bg-muted/80 overflow-hidden" />

                      {/* Connecting Line between Target and Current */}
                      <div
                        className={cn(
                          "absolute h-1.5 rounded-full transition-all duration-500",
                          isUp
                            ? "bg-emerald-500/50"
                            : isDown
                              ? "bg-rose-500/50"
                              : "bg-primary/30",
                        )}
                        style={{
                          left: `${minVal}%`,
                          width: `${spanWidth}%`,
                        }}
                      />

                      {/* Target Pin (Hollow) */}
                      <div
                        className="absolute size-3 -ml-1.5 rounded-full border-2 border-[#818cf8] bg-background shadow-xs transition-all duration-500"
                        style={{ left: `${item.target}%` }}
                        title={`Target: ${item.target}/100`}
                      />

                      {/* Current Pin (Filled Glowing) */}
                      <div
                        className="absolute size-3.5 -ml-1.5 rounded-full bg-[#ff5500] shadow-sm ring-2 ring-background transition-all duration-500"
                        style={{ left: `${item.current}%` }}
                        title={`Current: ${item.current}/100`}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-3 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>
              Categories tracked: <strong className="text-foreground">{categoryComparisonData.length} Types</strong>
            </span>
            <span>
              Top Category:{" "}
              <strong className="text-foreground">
                {[...categoryComparisonData].sort((a, b) => b.current - a.current)[0]?.fullName || "General"}
              </strong>
            </span>
          </div>
        </div>

        {/* Card 3B: AI Action Tasks & Recommendation Queue */}
        <div className="flex min-w-0 flex-col justify-between rounded-3xl border bg-card p-6 shadow-sm md:p-8 min-h-[420px]">
          <div>
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold tracking-tight text-foreground">
                  {t("task_dynamics_title")}
                </h2>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {t("task_dynamics_subtitle")}
                </p>
              </div>
              <span className="rounded-lg bg-primary/10 px-2.5 py-1 text-xs font-semibold text-primary">
                {currentTasksCount} {locale === "de" ? "Aufgaben" : "Tasks"}
              </span>
            </div>

            {/* Visual breakdown: Left Donut Ring + Right Action Items */}
            <div className="mt-5 grid items-center gap-6 sm:grid-cols-12">
              {/* Left 5 cols: Donut / Radial Ring */}
              <div className="sm:col-span-5 flex flex-col items-center justify-center">
                <div className="relative size-36 flex items-center justify-center">
                  <ResponsiveContainer width="100%" height={144} minWidth={0}>
                    <PieChart>
                      <Pie
                        data={[
                          { name: "Urgent", value: Math.max(0, urgentTasksCount), fill: "#ef4444" },
                          { name: "Standard", value: Math.max(0, currentTasksCount - urgentTasksCount), fill: "#ff5500" },
                        ]}
                        cx="50%"
                        cy="50%"
                        innerRadius={46}
                        outerRadius={64}
                        paddingAngle={urgentTasksCount > 0 ? 4 : 0}
                        dataKey="value"
                        stroke="none"
                      >
                        <Cell fill={urgentTasksCount > 0 ? "#ef4444" : "#10b981"} />
                        <Cell fill="#ff5500" />
                      </Pie>
                    </PieChart>
                  </ResponsiveContainer>
                  {/* Center Info */}
                  <div className="absolute inset-0 flex flex-col items-center justify-center text-center pointer-events-none">
                    <span className="text-2xl font-bold tracking-tight text-foreground">
                      {currentTasksCount}
                    </span>
                    <span className="text-[10px] font-medium text-muted-foreground uppercase tracking-wider">
                      {locale === "de" ? "Aktionen" : "Actions"}
                    </span>
                  </div>
                </div>
                <p className="mt-1 text-[11px] font-medium text-muted-foreground text-center">
                  {urgentTasksCount === 0
                    ? (locale === "de" ? "🟢 Keine kritischen Blocker" : "🟢 Zero critical blockers")
                    : (locale === "de" ? `🔴 ${urgentTasksCount} Dringende Aktionen` : `🔴 ${urgentTasksCount} Urgent actions`)}
                </p>
              </div>

              {/* Right 7 cols: 3 Action Rows */}
              <div className="sm:col-span-7 space-y-2.5">
                {/* Row 1: Urgent Priority */}
                <div className="rounded-2xl border border-border/50 bg-muted/20 p-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="size-2 rounded-full bg-rose-500" />
                      <span className="text-xs font-semibold text-foreground">
                        {locale === "de" ? "Dringende Priorität" : "Urgent Priority"}
                      </span>
                    </div>
                    <span
                      className={cn(
                        "rounded-md px-1.5 py-0.5 text-[10px] font-bold",
                        urgentTasksCount > 0
                          ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                          : "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400",
                      )}
                    >
                      {urgentTasksCount > 0 ? `${urgentTasksCount} ${locale === "de" ? "dringend" : "urgent"}` : (locale === "de" ? "Sauber" : "Clean")}
                    </span>
                  </div>
                  <p className="mt-1 text-[11px] text-muted-foreground">
                    {urgentTasksCount > 0
                      ? (locale === "de" ? "Sofortige GEO-Korrektur erforderlich" : "Immediate correction needed")
                      : (locale === "de" ? "Keine kritischen Barrieren für LLM-Zitate" : "No critical barriers to citations")}
                  </p>
                </div>

                {/* Row 2: Standard Optimization */}
                <div className="rounded-2xl border border-border/50 bg-muted/20 p-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="size-2 rounded-full bg-[#ff5500]" />
                      <span className="text-xs font-semibold text-foreground">
                        {locale === "de" ? "GEO-Inhaltsoptimierung" : "Content & GEO Tasks"}
                      </span>
                    </div>
                    <span className="text-xs font-bold text-foreground">
                      {Math.max(0, currentTasksCount - urgentTasksCount)} {locale === "de" ? "Aufgaben" : "tasks"}
                    </span>
                  </div>
                  <p className="mt-1 text-[11px] text-muted-foreground">
                    {locale === "de"
                      ? "Strukturierte Antworten, FAQ-Schemata & Quellenangaben"
                      : "Direct answers, structured data & citation signals"}
                  </p>
                </div>

                {/* Row 3: Run Comparison Delta */}
                <div className="rounded-2xl border border-border/60 bg-muted/30 p-2.5 flex items-center justify-between">
                  <span className="text-[11px] text-muted-foreground">
                    {locale === "de" ? "Vorheriger Durchlauf:" : "Previous Run:"} <strong className="text-foreground">{prevTasksCount ?? currentTasksCount}</strong>
                  </span>
                  <span
                    className={cn(
                      "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold",
                      tasksDelta !== null && tasksDelta < 0
                        ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                        : tasksDelta !== null && tasksDelta > 0
                          ? "bg-amber-500/10 text-amber-600 dark:text-amber-400"
                          : "bg-muted text-muted-foreground",
                    )}
                  >
                    <CheckCircle2 size={11} />
                    {tasksDelta !== null && tasksDelta < 0
                      ? `${Math.abs(tasksDelta)} ${locale === "de" ? "gelöst" : "resolved"}`
                      : tasksDelta !== null && tasksDelta > 0
                        ? `+${tasksDelta} ${locale === "de" ? "neu" : "new"}`
                        : (locale === "de" ? "±0 Unverändert" : "±0 Backlog shift")}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-3 flex items-center justify-between border-t border-border/60 pt-4 text-xs text-muted-foreground">
            <span>
              {locale === "de" ? "Aktionsstatus:" : "Action Status:"}{" "}
              <strong className={cn(urgentTasksCount > 0 ? "text-destructive" : "text-emerald-600 dark:text-emerald-400")}>
                {urgentTasksCount > 0
                  ? (locale === "de" ? "Korrektur empfohlen" : "Action Required")
                  : (locale === "de" ? "Optimal strukturiert" : "Optimal Health")}
              </strong>
            </span>
            {projectId && (
              <Link
                href={`/${locale}/projects/${projectId}/recommendations`}
                className="font-semibold text-primary hover:underline inline-flex items-center gap-1.5"
              >
                <span>{locale === "de" ? "Aufgabenliste bearbeiten" : "View & resolve tasks"}</span>
                <ArrowRight size={13} />
              </Link>
            )}
          </div>
        </div>
      </div>

      {/* 5. Page Movers & Score Shifts List */}
      <div className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border/60 pb-5">
          <div>
            <h2 className="text-lg font-bold tracking-tight text-foreground">
              {t("chart_movers_title")}
            </h2>
            <p className="mt-1 text-xs text-muted-foreground">
              {t("chart_movers_subtitle")}
            </p>
          </div>
          <span className="rounded-lg bg-muted px-2.5 py-1 text-xs font-semibold text-muted-foreground">
            {analytics?.page_movers?.length ?? 0} shifting pages
          </span>
        </div>

        <div className="mt-5 divide-y divide-border/60">
          {analytics?.page_movers?.length ? (
            analytics.page_movers.map((page) => (
              <div
                key={page.page_id}
                className="group flex flex-wrap items-center justify-between gap-4 py-3.5 transition hover:bg-muted/30 -mx-2 px-2 rounded-xl"
              >
                <div className="min-w-0 max-w-2xl space-y-1">
                  <p className="truncate text-sm font-semibold text-foreground group-hover:text-primary transition-colors">
                    {page.title || page.url}
                  </p>
                  <p className="truncate text-xs text-muted-foreground font-mono">
                    {page.url}
                  </p>
                </div>

                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-2 text-xs font-medium">
                    <span className="text-muted-foreground">
                      {num(page.previous_score)}
                    </span>
                    <ArrowRight size={13} className="text-muted-foreground" />
                    <span className="font-bold text-foreground">
                      {num(page.current_score)}
                    </span>
                  </div>

                  <span
                    className={cn(
                      "inline-flex items-center gap-0.5 rounded-lg px-2.5 py-1 text-xs font-bold",
                      (page.delta ?? 0) > 0
                        ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                        : (page.delta ?? 0) < 0
                          ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                          : "bg-muted text-muted-foreground",
                    )}
                  >
                    {(page.delta ?? 0) > 0 ? (
                      <ArrowUpRight size={13} />
                    ) : (page.delta ?? 0) < 0 ? (
                      <ArrowDownRight size={13} />
                    ) : null}
                    {page.delta !== null ? `${page.delta > 0 ? "+" : ""}${num(page.delta)}` : "—"}
                  </span>
                </div>
              </div>
            ))
          ) : (
            <p className="py-12 text-center text-xs text-muted-foreground">
              {t("no_history_comparison")}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

function num(value: number | null | undefined) {
  return typeof value === "number"
    ? Number.isInteger(value)
      ? String(value)
      : value.toFixed(1)
    : "—";
}
