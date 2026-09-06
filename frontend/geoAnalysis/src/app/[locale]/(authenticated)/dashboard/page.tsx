"use client";

import {
  Edit3,
  FolderKanban,
  Plus,
  Scale,
} from "lucide-react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useState } from "react";
import { useTranslations } from "next-intl";

import { getWorkspaceOverview } from "@/api/reports";
import { listBenchmarkClusters } from "@/api/benchmarks";
import type { BenchmarkCluster, WorkspaceOverview } from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { CustomizableDashboard } from "@/components/dashboard-custom";
import { useResource } from "@/hooks/use-resource";
import { shouldOpenDashboardCustomizer } from "./dashboard-customizer-query";

type DashboardCopy = {
  analysisActive: string;
  attentionClear: string;
  attentionHigh: string;
  attentionLabel: string;
  benchmarkCompetitors: (values: { count: number }) => string;
  benchmarkCount: (values: { count: number }) => string;
  benchmarkEmptyDescription: string;
  benchmarkEmptyTitle: string;
  benchmarkLoading: string;
  benchmarkMembers: (values: { count: number }) => string;
  benchmarkOverview: string;
  benchmarkOverviewCaption: string;
  benchmarkPrimary: (values: { count: number }) => string;
  benchmarkUnavailable: string;
  coverage: string;
  coverageSummary: (values: { scored: number; total: number }) => string;
  customizeDashboard: string;
  emptyAttention: string;
  emptyWorkspaceDescription: string;
  emptyWorkspaceTitle: string;
  highPriority: string;
  lastAnalysis: string;
  loadError: string;
  newProject: string;
  newBenchmark: string;
  noComparison: string;
  notAnalyzed: string;
  openActions: string;
  openProject: (values: { project: string }) => string;
  projectCount: (values: { count: number }) => string;
  projectScore: string;
  projects: string;
  quickAccess: string;
  quickAccessCaption: string;
  retry: string;
  scoreDown: string;
  scoreUp: string;
  viewBenchmarks: string;
  viewAllProjects: string;
  workload: string;
  workloadCaption: string;
  workspaceEyebrow: string;
  workspaceSubtitle: string;
  workspaceTitle: string;
};

export default function DashboardPage() {
  return (
    <Suspense fallback={<ResourceState loading error={null} />}>
      <DashboardPageContent />
    </Suspense>
  );
}

function DashboardPageContent() {
  const { locale } = useParams<{ locale: string }>();
  const searchParams = useSearchParams();
  const t = useTranslations("workspace_dashboard");
  const loadOverview = useCallback(() => getWorkspaceOverview(), []);
  const overview = useResource<WorkspaceOverview>(loadOverview, true, "workspace-overview");
  const benchmarks = useResource(listBenchmarkClusters, true, "benchmark-clusters-list");

  const copy: DashboardCopy = {
    analysisActive: t("analysis_active"),
    attentionClear: t("attention_clear"),
    attentionHigh: t("attention_high"),
    attentionLabel: t("attention_label"),
    benchmarkCompetitors: (values) => t("benchmark_competitors", values),
    benchmarkCount: (values) => t("benchmark_count", values),
    benchmarkEmptyDescription: t("benchmark_empty_description"),
    benchmarkEmptyTitle: t("benchmark_empty_title"),
    benchmarkLoading: t("benchmark_loading"),
    benchmarkMembers: (values) => t("benchmark_members", values),
    benchmarkOverview: t("benchmark_overview"),
    benchmarkOverviewCaption: t("benchmark_overview_caption"),
    benchmarkPrimary: (values) => t("benchmark_primary", values),
    benchmarkUnavailable: t("benchmark_unavailable"),
    coverage: t("coverage"),
    coverageSummary: (values) => t("coverage_summary", values),
    customizeDashboard: t("customize_dashboard"),
    emptyAttention: t("empty_attention"),
    emptyWorkspaceDescription: t("empty_workspace_description"),
    emptyWorkspaceTitle: t("empty_workspace_title"),
    highPriority: t("high_priority"),
    lastAnalysis: t("last_analysis"),
    loadError: t("load_error"),
    newProject: t("new_project"),
    newBenchmark: t("new_benchmark"),
    noComparison: t("no_comparison"),
    notAnalyzed: t("not_analyzed"),
    openActions: t("open_actions"),
    openProject: (values) => t("open_project", values),
    projectCount: (values) => t("project_count", values),
    projectScore: t("project_score"),
    projects: t("projects"),
    quickAccess: t("quick_access"),
    quickAccessCaption: t("quick_access_caption"),
    retry: t("retry"),
    scoreDown: t("score_down"),
    scoreUp: t("score_up"),
    viewBenchmarks: t("view_benchmarks"),
    viewAllProjects: t("view_all_projects"),
    workload: t("workload"),
    workloadCaption: t("workload_caption"),
    workspaceEyebrow: t("workspace_eyebrow"),
    workspaceSubtitle: t("workspace_subtitle"),
    workspaceTitle: t("workspace_title"),
  };

  if (overview.isLoading) return <ResourceState loading error={null} />;
  if (overview.error || !overview.data) {
    return <ResourceState loading={false} error={overview.error || copy.loadError} onRetry={overview.reload} />;
  }

  return (
    <Dashboard
      data={overview.data}
      locale={locale}
      copy={copy}
      benchmarks={benchmarks.data?.clusters ?? null}
      benchmarksLoading={benchmarks.isLoading}
      benchmarksError={benchmarks.error}
      onRetryBenchmarks={benchmarks.reload}
      openCustomizer={shouldOpenDashboardCustomizer(searchParams.get("customize"))}
    />
  );
}

function Dashboard({ data, locale, copy, benchmarks, benchmarksLoading, benchmarksError, onRetryBenchmarks, openCustomizer }: { data: WorkspaceOverview; locale: string; copy: DashboardCopy; benchmarks: BenchmarkCluster[] | null; benchmarksLoading: boolean; benchmarksError: string | null; onRetryBenchmarks: () => void; openCustomizer: boolean }) {
  const [isEditing, setIsEditing] = useState(openCustomizer);

  useEffect(() => {
    setIsEditing(openCustomizer);
  }, [openCustomizer]);

  return (
    <div className="w-full space-y-6 pb-10">
      <Hero data={data} locale={locale} copy={copy} isEditing={isEditing} onToggleEditing={() => setIsEditing((current) => !current)} />

      {data.project_count === 0 ? (
        <EmptyWorkspace locale={locale} copy={copy} />
      ) : (
        <CustomizableDashboard
          scope="workspace"
          scopeId="main"
          contextData={{
            overview: data,
            locale,
            benchmarks,
            benchmarksLoading,
            benchmarksError,
            onRetryBenchmarks,
          }}
          isEditMode={isEditing}
          onToggleEditMode={setIsEditing}
          hideToolbarWhenNotEditing
        />
      )}
    </div>
  );
}

function Hero({ data, locale, copy, isEditing, onToggleEditing }: { data: WorkspaceOverview; locale: string; copy: DashboardCopy; isEditing: boolean; onToggleEditing: () => void }) {
  return (
    <header className="relative isolate overflow-hidden rounded-[2rem] bg-[#f45d12] px-6 py-7 text-white shadow-[0_20px_50px_rgba(244,93,18,0.22)] dark:bg-[#7d2c0b] md:px-9 md:py-8">
      <div className="absolute inset-0 -z-10 bg-[radial-gradient(circle_at_8%_4%,rgba(255,255,255,0.26),transparent_30%),linear-gradient(145deg,#f7671f_0%,#f45d12_58%,#c9440d_100%)] dark:bg-[radial-gradient(circle_at_12%_4%,rgba(255,177,117,0.22),transparent_28%),linear-gradient(145deg,#8b2f0b_0%,#642108_62%,#2b1711_100%)]" />
      <div className="absolute -right-16 -top-28 -z-10 size-[25rem] rounded-full border-[28px] border-black/10" />
      <div className="absolute -bottom-36 right-1/4 -z-10 size-56 rounded-full border-[18px] border-white/10" />
      <div className="relative grid gap-7 lg:grid-cols-[minmax(0,1fr)_auto] lg:items-end">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-white/70">{copy.workspaceEyebrow}</p>
          <h1 className="mt-3 max-w-3xl text-3xl font-semibold tracking-[-0.045em] md:text-5xl">{copy.workspaceTitle}</h1>
          <p className="mt-3 max-w-xl text-sm leading-6 text-white/82 md:text-base">{copy.workspaceSubtitle}</p>
          <span className="mt-6 inline-flex rounded-full border border-white/20 bg-white/10 px-3 py-1.5 text-xs font-semibold text-white backdrop-blur-sm">{copy.projectCount({ count: data.project_count })}</span>
        </div>
        <div className="flex flex-wrap gap-3 lg:justify-end">
          {!isEditing ? <button type="button" onClick={onToggleEditing} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-white/25 bg-white/10 px-4 py-3 text-sm font-semibold text-white backdrop-blur-sm transition hover:bg-white/18"><Edit3 size={16} />{copy.customizeDashboard}</button> : null}
          <Link href={`/${locale}/benchmarks`} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-white/25 bg-white/10 px-4 py-3 text-sm font-semibold text-white backdrop-blur-sm transition hover:bg-white/18">
            <Scale size={16} />{copy.viewBenchmarks}
          </Link>
          <Link href={`/${locale}/projects`} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-white/25 bg-white/10 px-4 py-3 text-sm font-semibold text-white backdrop-blur-sm transition hover:bg-white/18">
            <FolderKanban size={16} />{copy.viewAllProjects}
          </Link>
          <Link href={`/${locale}/projects/new`} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-white px-4 py-3 text-sm font-semibold text-[#d94e0e] shadow-lg transition hover:-translate-y-0.5 hover:shadow-xl">
            <Plus size={16} />{copy.newProject}
          </Link>
        </div>
      </div>
    </header>
  );
}

function EmptyWorkspace({ locale, copy }: { locale: string; copy: DashboardCopy }) {
  return (
    <section className="rounded-[1.7rem] border border-dashed bg-card px-6 py-14 text-center shadow-sm">
      <span className="mx-auto flex size-12 items-center justify-center rounded-2xl bg-primary/10 text-primary">
        <FolderKanban size={22} />
      </span>
      <h2 className="mt-5 text-2xl font-semibold tracking-tight">{copy.emptyWorkspaceTitle}</h2>
      <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-muted-foreground">{copy.emptyWorkspaceDescription}</p>
      <Link href={`/${locale}/projects/new`} className="mt-6 inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-sm">
        <Plus size={16} />{copy.newProject}
      </Link>
    </section>
  );
}
