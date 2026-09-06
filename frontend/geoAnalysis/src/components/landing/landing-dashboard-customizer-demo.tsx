"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { LayoutDashboard, MousePointer2, Sparkles } from "lucide-react";
import type { BenchmarkCluster, WorkspaceOverview, WorkspaceProjectSummary } from "@/api/types";
import { CustomizableDashboard } from "@/components/dashboard-custom/components/CustomizableDashboard";
import type { UserWidgetItem } from "@/components/dashboard-custom/types";

interface LandingDashboardCustomizerDemoProps {
  locale: string;
  isDe: boolean;
  isInteractive?: boolean;
  variant?: "framed" | "embedded";
  storageScopeId?: string;
}

const DEMO_PROJECTS: WorkspaceProjectSummary[] = [
  {
    project: {
      id: "landing-demo-thws",
      name: "THWS Bachelor Business and Engineering",
      domain: "fwi.thws.de",
      website_url: "https://fwi.thws.de",
    },
    score: 78,
    previous_score: 73.8,
    score_delta: 4.2,
    scored_pages: 44,
    total_pages: 44,
    score_coverage: 100,
    urls_done: 44,
    urls_total: 44,
    urls_failed: 0,
    pdfs_parsed: 18,
    pdfs_total: 18,
    pdfs_failed: 0,
    pdf_score_average: 82,
    open_actions: 26,
    high_priority_actions: 3,
    latest_run_status: "completed",
    latest_run_stage: "reporting",
    latest_run_at: "2026-09-05T10:00:00Z",
    estimated_cost: 2.05,
    history: [
      { analysis_at: "2026-04-01T10:00:00Z", score: 62 },
      { analysis_at: "2026-06-01T10:00:00Z", score: 70 },
      { analysis_at: "2026-09-05T10:00:00Z", score: 78 },
    ],
  },
  {
    project: {
      id: "landing-demo-tum",
      name: "TU München · Informatics",
      domain: "in.tum.de",
      website_url: "https://www.in.tum.de",
    },
    score: 74,
    previous_score: 70.1,
    score_delta: 3.9,
    scored_pages: 38,
    total_pages: 42,
    score_coverage: 90.5,
    urls_done: 42,
    urls_total: 42,
    urls_failed: 0,
    pdfs_parsed: 9,
    pdfs_total: 10,
    pdfs_failed: 0,
    pdf_score_average: 76,
    open_actions: 18,
    high_priority_actions: 2,
    latest_run_status: "completed",
    latest_run_stage: "reporting",
    latest_run_at: "2026-09-04T10:00:00Z",
    estimated_cost: 0.22,
    history: [
      { analysis_at: "2026-04-01T10:00:00Z", score: 65 },
      { analysis_at: "2026-06-01T10:00:00Z", score: 70.1 },
      { analysis_at: "2026-09-04T10:00:00Z", score: 74 },
    ],
  },
  {
    project: {
      id: "landing-demo-oth",
      name: "OTH Regensburg · Informatik",
      domain: "oth-regensburg.de",
      website_url: "https://www.oth-regensburg.de",
    },
    score: 62,
    previous_score: 61.3,
    score_delta: 0.7,
    scored_pages: 31,
    total_pages: 52,
    score_coverage: 59.6,
    urls_done: 52,
    urls_total: 52,
    urls_failed: 1,
    pdfs_parsed: 12,
    pdfs_total: 14,
    pdfs_failed: 1,
    pdf_score_average: 69,
    open_actions: 40,
    high_priority_actions: 8,
    latest_run_status: "completed",
    latest_run_stage: "reporting",
    latest_run_at: "2026-09-03T10:00:00Z",
    estimated_cost: 0.22,
    history: [
      { analysis_at: "2026-04-01T10:00:00Z", score: 55 },
      { analysis_at: "2026-06-01T10:00:00Z", score: 61.3 },
      { analysis_at: "2026-09-03T10:00:00Z", score: 62 },
    ],
  },
  {
    project: {
      id: "landing-demo-fau",
      name: "FAU Erlangen-Nürnberg · AI",
      domain: "fau.de",
      website_url: "https://www.fau.de",
    },
    score: 59,
    previous_score: 55.2,
    score_delta: 3.8,
    scored_pages: 27,
    total_pages: 39,
    score_coverage: 69.2,
    urls_done: 39,
    urls_total: 39,
    urls_failed: 0,
    pdfs_parsed: 7,
    pdfs_total: 8,
    pdfs_failed: 0,
    pdf_score_average: 64,
    open_actions: 29,
    high_priority_actions: 5,
    latest_run_status: "completed",
    latest_run_stage: "reporting",
    latest_run_at: "2026-09-02T10:00:00Z",
    estimated_cost: 0.01,
    history: [
      { analysis_at: "2026-04-01T10:00:00Z", score: 48 },
      { analysis_at: "2026-06-01T10:00:00Z", score: 55.2 },
      { analysis_at: "2026-09-02T10:00:00Z", score: 59 },
    ],
  },
];

const DEMO_OVERVIEW: WorkspaceOverview = {
  project_count: DEMO_PROJECTS.length,
  portfolio_score: 68.25,
  scored_pages: 140,
  total_pages: 177,
  score_coverage: 79.1,
  active_analyses: 0,
  crawl_pdf_failures: 1,
  open_actions: 113,
  high_priority_actions: 18,
  projects: DEMO_PROJECTS,
  total_spend: 2.5,
  cost_currency: "USD",
};

const DEMO_BENCHMARKS: BenchmarkCluster[] = [
  {
    id: "landing-demo-benchmark",
    name: "Bavaria Computer Science Benchmark",
    description: "Illustrative peer comparison for the interactive landing demo.",
    preset_key: null,
    discipline: "computer_science",
    members: DEMO_PROJECTS.map((item, index) => ({
      project_id: item.project.id,
      name: item.project.name,
      domain: item.project.domain,
      website_url: item.project.website_url,
      role: index === 0 ? "primary" : "competitor",
      sort_order: index,
    })),
    created_at: "2026-09-01T09:00:00Z",
    updated_at: "2026-09-05T10:00:00Z",
  },
];

const LANDING_WORKSPACE_LAYOUT: UserWidgetItem[] = [
  { instanceId: "landing-kpi", widgetId: "ws_kpi_metrics", col: 0, row: 0, colSpan: 12, rowSpan: 1 },
  { instanceId: "landing-spend", widgetId: "ws_total_spend_tracker", col: 0, row: 1, colSpan: 6, rowSpan: 2 },
  { instanceId: "landing-ranking", widgetId: "ws_projects_ranking", col: 6, row: 1, colSpan: 6, rowSpan: 2 },
  { instanceId: "landing-workload", widgetId: "ws_workload_progress", col: 0, row: 3, colSpan: 6, rowSpan: 3 },
  { instanceId: "landing-benchmark", widgetId: "ws_benchmark_summary", col: 6, row: 3, colSpan: 6, rowSpan: 3 },
];

/**
 * A real instance of the dashboard layout engine, isolated from the signed-in
 * dashboard by its own browser-storage scope. Only the displayed data is demo
 * data; add, resize, drag, remove and reset all use production code.
 */
export function LandingDashboardCustomizerDemo({
  locale,
  isDe,
  isInteractive = true,
  variant = "framed",
  storageScopeId = "landing-dashboard-customizer-demo-v1",
}: LandingDashboardCustomizerDemoProps) {
  const [isEditing, setIsEditing] = useState(true);
  // The layout engine measures the browser container and restores the demo's
  // localStorage layout. Neither value exists during SSR, so rendering the
  // canvas before mount can produce different server/client heights.
  const [hasMounted, setHasMounted] = useState(false);

  useEffect(() => {
    setHasMounted(true);
  }, []);

  const dashboard = hasMounted ? (
    <div
      className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-3 pb-5 pt-3 sm:px-5"
      onClickCapture={(event) => {
        if (event.target instanceof Element && event.target.closest("a")) {
          event.preventDefault();
        }
      }}
    >
      <CustomizableDashboard
        scope="workspace"
        scopeId={storageScopeId}
        layoutPreset={LANDING_WORKSPACE_LAYOUT}
        contextData={{
          overview: DEMO_OVERVIEW,
          locale,
          benchmarks: DEMO_BENCHMARKS,
          benchmarksLoading: false,
          benchmarksError: null,
          onRetryBenchmarks: () => undefined,
        }}
        isEditMode={isEditing}
        onToggleEditMode={setIsEditing}
      />
    </div>
  ) : (
    <div
      aria-hidden="true"
      className="min-h-[760px] rounded-3xl border border-slate-200/80 bg-slate-50/80 dark:border-white/10 dark:bg-white/[0.025]"
    />
  );

  if (variant === "embedded") {
    return <div className={isInteractive ? "pointer-events-auto" : "pointer-events-none"}>{dashboard}</div>;
  }

  return (
    <section
      className={`flex h-full max-h-[78vh] w-full max-w-6xl flex-col overflow-hidden rounded-[1.75rem] border border-slate-200/90 bg-[#f8fafc] text-slate-950 shadow-[0_28px_110px_rgba(2,6,23,0.42)] dark:border-white/15 dark:bg-[#0a0e16] dark:text-white ${
        isInteractive ? "pointer-events-auto" : "pointer-events-none"
      }`}
    >
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white/90 px-4 py-3 backdrop-blur sm:px-5 dark:border-white/10 dark:bg-white/[0.035]">
        <div className="flex min-w-0 items-center gap-3">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-[#f45d12] text-white shadow-lg shadow-orange-500/20">
            <LayoutDashboard size={18} />
          </span>
          <div className="min-w-0">
            <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-[#f45d12]">
              {isDe ? "Interaktive Vorschau" : "Interactive preview"}
            </p>
            <h2 className="truncate text-sm font-black tracking-tight sm:text-base">
              {isDe ? "Dashboard anpassen" : "Customize dashboard"}
            </h2>
          </div>
        </div>
        <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/25 bg-emerald-500/10 px-2.5 py-1 text-[10px] font-bold text-emerald-700 dark:text-emerald-300">
          <span className="size-1.5 rounded-full bg-emerald-500" />
          {isEditing
            ? isDe
              ? "Bearbeitungsmodus aktiv"
              : "Edit mode active"
            : isDe
              ? "Vorschau bereit"
              : "Preview ready"}
        </span>
      </header>

      <div className="flex items-center gap-2 border-b border-orange-200 bg-orange-50 px-4 py-2 text-[11px] font-medium text-orange-800 dark:border-orange-400/20 dark:bg-orange-400/10 dark:text-orange-100">
        <MousePointer2 className="size-3.5 shrink-0" />
        <span>
          {isDe
            ? "Widgets ziehen, Größe ändern, hinzufügen oder das Standard-Layout wiederherstellen."
            : "Drag, resize, add widgets, or restore the default layout."}
        </span>
      </div>

      {dashboard}

      <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-200 bg-white/90 px-4 py-2.5 text-[11px] text-slate-500 dark:border-white/10 dark:bg-white/[0.035] dark:text-white/55">
        <span className="inline-flex items-center gap-1.5">
          <Sparkles className="size-3 text-[#f45d12]" />
          {isDe ? "Layout wird in diesem Browser gespeichert" : "Layout is saved in this browser"}
        </span>
        <Link
          href={`/${locale}/dashboard?customize=1`}
          className="font-bold text-[#e9540d] transition-colors hover:text-[#bd4106]"
        >
          {isDe ? "Zum echten Dashboard →" : "Open the real dashboard →"}
        </Link>
      </footer>
    </section>
  );
}
