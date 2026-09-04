"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Bot,
  Scale,
  Settings2,
  SlidersHorizontal,
  TrendingUp,
} from "lucide-react";
import Link from "next/link";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";

import { triggerProjectAnalysis } from "@/api/pipelines";
import { getProjectDashboardAnalytics, getProjectScoreHistory } from "@/api/projects";
import { getProjectReportPages } from "@/api/reports";
import { listProjectTasks } from "@/api/tasks";
import type {
  HistoricalScorePoint,
  ProjectDashboardAnalytics,
  ReportPageList,
} from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { CustomizableDashboard } from "@/components/dashboard-custom";
import { useProjectAnalysis } from "@/hooks/use-project-data";
import { useResource } from "@/hooks/use-resource";
import { activeRunFromError } from "@/lib/pipeline-runs";
import { cn } from "@/lib/utils";

type View = "current" | "changes";

export default function ProjectOverviewPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const router = useRouter();
  const query = useSearchParams();
  const t = useTranslations("project_overview");

  const analysis = useProjectAnalysis(id);
  const initialView = (query.get("view") === "changes" ? "changes" : "current") as View;
  const [view, setView] = useState<View>(initialView);

  useEffect(() => {
    setView(initialView);
  }, [initialView]);

  const analytics = useResource<ProjectDashboardAnalytics>(
    useCallback(() => getProjectDashboardAnalytics(id), [id]),
    Boolean(id),
    id ? `project-analytics-${id}` : undefined,
  );
  const history = useResource<{ points: HistoricalScorePoint[] }>(
    useCallback(() => getProjectScoreHistory(id), [id]),
    Boolean(id),
    id ? `project-history-${id}` : undefined,
  );
  const tasks = useResource(
    useCallback(() => listProjectTasks(id, { limit: 1 }), [id]),
    Boolean(id),
    id ? `project-tasks-summary-${id}` : undefined,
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
    id ? `project-pages-100-${id}` : undefined,
  );

  const [starting, setStarting] = useState(false);
  const [isCustomizing, setIsCustomizing] = useState(false);
  const [benchmarkMode, setBenchmarkMode] = useState<"previous" | "baseline" | "all">("previous");
  const points = useMemo(() => {
    return (history.data?.points ?? []).filter((p) => p.overall_score !== null);
  }, [history.data?.points]);
  const hasMultipleRuns = points.length >= 2;

  const currentTabRef = useRef<HTMLButtonElement>(null);
  const changesTabRef = useRef<HTMLButtonElement>(null);
  const [tabIndicatorStyle, setTabIndicatorStyle] = useState({ left: 4, width: 0, opacity: 0 });

  useEffect(() => {
    const activeEl = view === "current" ? currentTabRef.current : changesTabRef.current;
    if (activeEl) {
      setTabIndicatorStyle({
        left: activeEl.offsetLeft,
        width: activeEl.offsetWidth,
        opacity: 1,
      });
    }
  }, [view, hasMultipleRuns]);

  const prevTargetRef = useRef<HTMLButtonElement>(null);
  const baseTargetRef = useRef<HTMLButtonElement>(null);
  const allTargetRef = useRef<HTMLButtonElement>(null);
  const [targetIndicatorStyle, setTargetIndicatorStyle] = useState({ left: 0, width: 0, opacity: 0 });

  useEffect(() => {
    if (view !== "changes") return;
    const activeEl =
      benchmarkMode === "previous"
        ? prevTargetRef.current
        : benchmarkMode === "baseline"
          ? baseTargetRef.current
          : allTargetRef.current;
    if (activeEl) {
      setTargetIndicatorStyle({
        left: activeEl.offsetLeft,
        width: activeEl.offsetWidth,
        opacity: 1,
      });
    }
  }, [view, benchmarkMode]);

  if (analysis.isLoading || !analysis.data) {
    return (
      <ResourceState
        loading={analysis.isLoading}
        error={analysis.error}
        onRetry={analysis.reload}
      />
    );
  }

  const { project, urls, pdfs } = analysis.data;

  const handleSwitchView = (nextView: View) => {
    setView(nextView);
    const next = new URLSearchParams(query.toString());
    if (nextView === "current") {
      next.delete("view");
    } else {
      next.set("view", "changes");
    }
    const search = next.toString();
    window.history.replaceState(null, "", `/${locale}/projects/${id}/overview${search ? `?${search}` : ""}`);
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

  // Calculate overall score & coverage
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
    <div className="space-y-8 pb-12">
      {/* Header */}
      <header className="flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-6">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="flex size-2 rounded-full bg-emerald-500" />
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              {project.name}
            </span>
          </div>
          <h1 className="text-3xl font-bold tracking-tight text-foreground">
            {t("title")}
          </h1>
          <p className="text-xs font-mono text-muted-foreground">
            {project.domain} · {urls.total} URLs · {pdfs.total} PDFs
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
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
            type="button"
            onClick={() => setIsCustomizing((prev) => !prev)}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-xl border px-3.5 py-2.5 text-xs font-semibold transition cursor-pointer select-none",
              isCustomizing
                ? "border-primary/60 bg-primary/10 text-primary ring-2 ring-primary/20 shadow-xs"
                : "border-border bg-background text-muted-foreground hover:bg-muted hover:text-foreground",
            )}
            title={locale === "de" ? "Dashboard anpassen, Widgets verschieben und skalieren" : "Customize dashboard layout, drag and resize widgets"}
          >
            <SlidersHorizontal size={14} />
            <span>
              {isCustomizing
                ? (locale === "de" ? "Fertig anpassen" : "Done Customizing")
                : (locale === "de" ? "Anpassen" : "Customize")}
            </span>
          </button>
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
        {/* Left Side: View Tabs with Exact Dynamic Sliding Indicator */}
        <div className="relative inline-flex items-center rounded-2xl border border-input/60 bg-muted/60 p-1 shadow-inner select-none">
          {/* Sliding Pill Indicator */}
          <div
            className="absolute top-1 bottom-1 rounded-xl bg-card shadow-xs border border-border transition-all duration-300 ease-out pointer-events-none"
            style={{
              left: `${tabIndicatorStyle.left}px`,
              width: `${tabIndicatorStyle.width}px`,
              opacity: tabIndicatorStyle.opacity,
            }}
          />

          <button
            ref={currentTabRef}
            type="button"
            onClick={() => handleSwitchView("current")}
            className={cn(
              "relative z-10 rounded-xl px-4 py-2 text-xs font-semibold transition-colors duration-200 cursor-pointer whitespace-nowrap",
              view === "current" ? "text-foreground font-bold" : "text-muted-foreground hover:text-foreground",
            )}
          >
            {t("tab_current_run")}
          </button>
          <button
            ref={changesTabRef}
            type="button"
            onClick={() => handleSwitchView("changes")}
            className={cn(
              "relative z-10 rounded-xl px-4 py-2 text-xs font-semibold transition-colors duration-200 cursor-pointer flex items-center gap-1.5 whitespace-nowrap",
              view === "changes" ? "text-foreground font-bold" : "text-muted-foreground hover:text-foreground",
            )}
          >
            <span>{t("tab_changes")}</span>
            {hasMultipleRuns && (
              <span className="rounded-full bg-primary/10 px-1.5 py-0.5 text-[10px] font-bold text-primary">
                {points.length} runs
              </span>
            )}
          </button>
        </div>

        {/* Right Side: Benchmark Target Selector (Only on Changes tab when 2+ runs exist) */}
        {view === "changes" && hasMultipleRuns && (
          <div className="relative inline-flex items-center gap-1 rounded-2xl bg-muted/60 p-1 border border-border/60 text-xs font-semibold shadow-inner select-none">
            <span className="px-2 text-[11px] font-medium text-muted-foreground hidden sm:inline">Target:</span>
            <div className="relative inline-flex items-center">
              {/* Sliding Pill for Target */}
              <div
                className="absolute top-0 bottom-0 rounded-xl bg-card shadow-xs border border-border/60 transition-all duration-300 ease-out pointer-events-none"
                style={{
                  left: `${targetIndicatorStyle.left}px`,
                  width: `${targetIndicatorStyle.width}px`,
                  opacity: targetIndicatorStyle.opacity,
                }}
              />

              <button
                ref={prevTargetRef}
                type="button"
                onClick={() => setBenchmarkMode("previous")}
                className={cn(
                  "relative z-10 px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-colors duration-200 cursor-pointer whitespace-nowrap",
                  benchmarkMode === "previous"
                    ? "text-foreground font-bold"
                    : "text-muted-foreground hover:text-foreground",
                )}
              >
                {t("benchmark_previous")}
              </button>
              <button
                ref={baseTargetRef}
                type="button"
                onClick={() => setBenchmarkMode("baseline")}
                className={cn(
                  "relative z-10 px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-colors duration-200 cursor-pointer whitespace-nowrap",
                  benchmarkMode === "baseline"
                    ? "text-foreground font-bold"
                    : "text-muted-foreground hover:text-foreground",
                )}
              >
                {t("benchmark_baseline")}
              </button>
              <button
                ref={allTargetRef}
                type="button"
                onClick={() => setBenchmarkMode("all")}
                className={cn(
                  "relative z-10 px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-colors duration-200 cursor-pointer whitespace-nowrap",
                  benchmarkMode === "all"
                    ? "text-foreground font-bold"
                    : "text-muted-foreground hover:text-foreground",
                )}
              >
                {t("benchmark_all_runs")}
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Main View Display */}
      {view === "current" ? (
        <CurrentRunView
          locale={locale}
          projectId={id}
          overallScore={overallScore}
          scoredPagesCount={scoredPagesCount}
          coveragePercent={coveragePercent}
          urls={urls}
          pdfs={pdfs}
          tasks={tasks.data}
          analytics={analytics.data}
          history={history.data}
          pagesList={pages.data?.pages ?? []}
          loadingPages={pages.isLoading}
          onStartAnalysis={() => void startAnalysis()}
          starting={starting}
          isEditMode={isCustomizing}
          onToggleEditMode={setIsCustomizing}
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
          isEditMode={isCustomizing}
          onToggleEditMode={setIsCustomizing}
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
  overallScore,
  scoredPagesCount,
  coveragePercent,
  urls,
  pdfs,
  tasks,
  analytics,
  history,
  pagesList,
  loadingPages = false,
  onStartAnalysis,
  starting,
  isEditMode,
  onToggleEditMode,
}: {
  locale: string;
  projectId: string;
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
  loadingPages?: boolean;
  onStartAnalysis?: () => void;
  starting?: boolean;
  isEditMode?: boolean;
  onToggleEditMode?: (editing: boolean) => void;
}) {
  return (
    <CustomizableDashboard
      scope="project"
      scopeId={projectId}
      isEditMode={isEditMode}
      onToggleEditMode={onToggleEditMode}
      hideToolbarWhenNotEditing={true}
      contextData={{
        projectId,
        locale,
        project: {
          id: projectId,
          name: "",
          domain: "",
        },
        urls,
        pdfs,
        tasks,
        analytics,
        history,
        pagesList,
        loadingPages,
        overallScore,
        scoredPagesCount,
        coveragePercent,
        onStartAnalysis,
        starting,
      }}
    />
  );
}


/**
 * Tab 2: Changes Since Previous Run View (Customizable Differential Dashboard)
 */
function ChangesView({
  locale,
  projectId = "",
  analytics,
  history,
  tasks,
  pagesList = [],
  benchmarkMode = "previous",
  onStartAnalysis,
  starting = false,
  isEditMode,
  onToggleEditMode,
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
  isEditMode?: boolean;
  onToggleEditMode?: (editing: boolean) => void;
}) {
  const points = useMemo(() => {
    return (history?.points ?? []).filter((p) => p.overall_score !== null);
  }, [history?.points]);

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
    <CustomizableDashboard
      scope="project_changes"
      scopeId={`${projectId}-changes`}
      isEditMode={isEditMode}
      onToggleEditMode={onToggleEditMode}
      hideToolbarWhenNotEditing={true}
      contextData={{
        projectId,
        locale,
        analytics,
        history,
        tasks,
        pagesList,
        benchmarkMode,
        onStartAnalysis,
        starting,
      }}
    />
  );
}
