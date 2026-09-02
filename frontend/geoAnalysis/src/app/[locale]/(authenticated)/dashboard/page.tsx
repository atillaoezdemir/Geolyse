"use client";

import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  ChevronRight,
  FileCheck2,
  FileText,
  FolderKanban,
  Plus,
  Sparkles,
  TrendingDown,
  TrendingUp,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import Link from "next/link";
import { useCallback, useMemo } from "react";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";

import { getWorkspaceOverview } from "@/api/reports";
import type { WorkspaceOverview, WorkspaceProjectSummary } from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

type DashboardCopy = {
  analysisActive: string;
  attentionClear: string;
  attentionHigh: string;
  attentionLabel: string;
  attentionWithFailures: (values: { actions: number; failures: number }) => string;
  coverage: string;
  coverageReady: string;
  coverageSummary: (values: { scored: number; total: number }) => string;
  emptyAttention: string;
  emptyWorkspaceDescription: string;
  emptyWorkspaceTitle: string;
  focusNow: string;
  highPriority: string;
  leadingProject: string;
  mostImproved: string;
  newProject: string;
  noComparison: string;
  noProjects: string;
  opportunityEmpty: string;
  opportunityLabel: string;
  openActions: string;
  openProject: string;
  performance: string;
  performanceCaption: string;
  performanceEmpty: string;
  portfolioScore: string;
  projectCount: (values: { count: number }) => string;
  projects: string;
  scoreChange: string;
  scoreLabel: string;
  scoreUp: string;
  scoreDown: string;
  workspaceEyebrow: string;
  workspaceTitle: string;
  workspaceSubtitle: string;
};

export default function DashboardPage() {
  const { locale } = useParams<{ locale: string }>();
  const t = useTranslations("workspace_dashboard");
  const loadOverview = useCallback(() => getWorkspaceOverview(), []);
  const overview = useResource<WorkspaceOverview>(loadOverview);

  const copy: DashboardCopy = {
    analysisActive: t("analysis_active"),
    attentionClear: t("attention_clear"),
    attentionHigh: t("attention_high"),
    attentionLabel: t("attention_label"),
    attentionWithFailures: (values) => t("attention_with_failures", values),
    coverage: t("coverage"),
    coverageReady: t("coverage_ready"),
    coverageSummary: (values) => t("coverage_summary", values),
    emptyAttention: t("empty_attention"),
    emptyWorkspaceDescription: t("empty_workspace_description"),
    emptyWorkspaceTitle: t("empty_workspace_title"),
    focusNow: t("focus_now"),
    highPriority: t("high_priority"),
    leadingProject: t("leading_project"),
    mostImproved: t("most_improved"),
    newProject: t("new_project"),
    noComparison: t("no_comparison"),
    noProjects: t("no_projects"),
    opportunityEmpty: t("opportunity_empty"),
    opportunityLabel: t("opportunity_label"),
    openActions: t("open_actions"),
    openProject: t("open_project"),
    performance: t("performance"),
    performanceCaption: t("performance_caption"),
    performanceEmpty: t("performance_empty"),
    portfolioScore: t("portfolio_score"),
    projectCount: (values) => t("project_count", values),
    projects: t("projects"),
    scoreChange: t("score_change"),
    scoreLabel: t("score_label"),
    scoreUp: t("score_up"),
    scoreDown: t("score_down"),
    workspaceEyebrow: t("workspace_eyebrow"),
    workspaceTitle: t("workspace_title"),
    workspaceSubtitle: t("workspace_subtitle"),
  };

  if (overview.isLoading) return <ResourceState loading error={null} />;
  if (overview.error || !overview.data) {
    return <ResourceState loading={false} error={overview.error || t("load_error")} onRetry={overview.reload} />;
  }

  return <Dashboard data={overview.data} locale={locale} copy={copy} />;
}

function Dashboard({ data, locale, copy }: { data: WorkspaceOverview; locale: string; copy: DashboardCopy }) {
  const projects = useMemo(
    () => [...data.projects].sort((a, b) => (b.score ?? -1) - (a.score ?? -1)),
    [data.projects],
  );
  const attentionProjects = useMemo(() => sortByAttention(projects), [projects]);
  const scoredProjects = useMemo(() => projects.filter((project) => project.score !== null), [projects]);
  const portfolioDelta = averageDelta(projects);
  const leadingProject = scoredProjects[0] ?? null;
  const mostImproved = projects
    .filter((project) => project.score_delta !== null)
    .sort((a, b) => (b.score_delta ?? 0) - (a.score_delta ?? 0))[0] ?? null;
  const focusProject = attentionProjects[0] ?? null;
  const attentionCount = data.open_actions + data.crawl_pdf_failures;

  return (
    <div className="mx-auto w-full max-w-[1560px] space-y-5 pb-10">
      <Hero data={data} locale={locale} portfolioDelta={portfolioDelta} copy={copy} />

      {data.project_count === 0 ? (
        <EmptyWorkspace locale={locale} copy={copy} />
      ) : (
        <>
          <section className={cn("grid gap-3", data.active_analyses ? "sm:grid-cols-2 xl:grid-cols-4" : "sm:grid-cols-3")}>
            <Metric icon={Sparkles} label={copy.portfolioScore} value={score(data.portfolio_score)} detail={<Delta value={portfolioDelta} copy={copy} />} tone="primary" />
            <Metric icon={FileCheck2} label={copy.coverage} value={percent(data.score_coverage)} detail={<span>{copy.coverageSummary({ scored: data.scored_pages, total: data.total_pages })}</span>} tone="success" />
            <Metric icon={AlertTriangle} label={copy.attentionLabel} value={String(attentionCount)} detail={<span>{attentionCount ? copy.attentionHigh : copy.attentionClear}</span>} tone={attentionCount ? "warning" : "default"} />
            {data.active_analyses ? <Metric icon={Activity} label={copy.analysisActive} value={String(data.active_analyses)} detail={<span>{copy.analysisActive}</span>} tone="primary" /> : null}
          </section>

          <section className="grid gap-5 xl:grid-cols-[minmax(0,1.45fr)_minmax(21rem,0.78fr)]">
            <PortfolioPerformance projects={scoredProjects} locale={locale} copy={copy} />
            <TopOpportunity project={focusProject} locale={locale} copy={copy} />
          </section>

          <Highlights leadingProject={leadingProject} mostImproved={mostImproved} focusProject={focusProject} locale={locale} copy={copy} />

          <section className="grid gap-5 xl:grid-cols-[minmax(0,1.18fr)_minmax(20rem,0.82fr)]">
            <CoverageMatrix projects={projects} locale={locale} copy={copy} />
            <AttentionQueue projects={attentionProjects} locale={locale} copy={copy} />
          </section>

          <AllProjects projects={projects} locale={locale} copy={copy} />
        </>
      )}
    </div>
  );
}

function Hero({ data, locale, portfolioDelta, copy }: { data: WorkspaceOverview; locale: string; portfolioDelta: number | null; copy: DashboardCopy }) {
  return <header className="relative isolate overflow-hidden rounded-[2rem] border bg-card px-6 py-7 shadow-sm md:px-9 md:py-9">
    <div className="absolute inset-0 -z-10 bg-[radial-gradient(circle_at_82%_18%,hsl(var(--primary)/0.19),transparent_29%),radial-gradient(circle_at_63%_110%,hsl(var(--primary)/0.08),transparent_32%)]" />
    <div className="absolute -right-14 top-9 -z-10 size-52 rounded-full border border-primary/15" />
    <div className="absolute -right-2 top-20 -z-10 size-32 rounded-full border border-primary/10" />
    <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_auto] lg:items-end">
      <div>
        <p className="text-xs font-bold uppercase tracking-[0.18em] text-primary">{copy.workspaceEyebrow}</p>
        <h1 className="mt-3 max-w-3xl text-3xl font-semibold tracking-tight text-foreground md:text-5xl">{copy.workspaceTitle}</h1>
        <p className="mt-3 max-w-xl text-sm leading-6 text-muted-foreground md:text-base">{copy.workspaceSubtitle}</p>
        <div className="mt-6 flex flex-wrap items-center gap-2">
          <span className="rounded-full border bg-background/80 px-3 py-1.5 text-xs font-semibold text-foreground shadow-sm">{copy.projectCount({ count: data.project_count })}</span>
          {portfolioDelta !== null ? <Delta value={portfolioDelta} copy={copy} badge /> : null}
        </div>
      </div>
      <div className="flex flex-col items-stretch gap-4 sm:flex-row sm:items-center lg:flex-col lg:items-end">
        <ScoreDial value={data.portfolio_score} label={copy.portfolioScore} />
        <Link href={`/${locale}/projects/new`} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-lg shadow-primary/20 transition hover:-translate-y-0.5 hover:shadow-primary/30"><Plus size={16} />{copy.newProject}</Link>
      </div>
    </div>
  </header>;
}

function PortfolioPerformance({ projects, locale, copy }: { projects: WorkspaceProjectSummary[]; locale: string; copy: DashboardCopy }) {
  const highestScore = Math.max(...projects.map((project) => project.score ?? 0), 1);
  return <article className="overflow-hidden rounded-[1.7rem] border bg-card shadow-sm">
    <div className="flex flex-wrap items-start justify-between gap-3 p-5 pb-4 md:p-6 md:pb-5">
      <SectionTitle icon={BarChart3} title={copy.performance} />
      <span className="rounded-full bg-primary/10 px-3 py-1.5 text-xs font-semibold text-primary">{copy.projects}: {projects.length}</span>
    </div>
    {projects.length ? <div className="border-t bg-muted/[0.18] p-5 md:p-6">
      <div className="space-y-4">{projects.slice(0, 6).map((project, index) => <Link href={`/${locale}/projects/${project.project.id}/overview`} key={project.project.id} className="group grid grid-cols-[1.6rem_minmax(0,1fr)_3.4rem] items-center gap-3">
        <span className="text-xs font-semibold tabular-nums text-muted-foreground/70">{String(index + 1).padStart(2, "0")}</span>
        <div className="min-w-0"><div className="mb-2 flex items-center justify-between gap-3"><span className="truncate text-sm font-semibold transition-colors group-hover:text-primary">{project.project.name}</span><Delta value={project.score_delta} copy={copy} compact /></div><div className="h-2 overflow-hidden rounded-full bg-muted"><div className="h-full rounded-full bg-gradient-to-r from-primary to-orange-400 transition-[width] duration-700" style={{ width: `${Math.max(((project.score ?? 0) / highestScore) * 100, 4)}%` }} /></div></div>
        <span className="text-right text-xl font-semibold tabular-nums text-foreground">{score(project.score)}</span>
      </Link>)}</div>
      <p className="mt-5 text-xs text-muted-foreground">{copy.performanceCaption}</p>
    </div> : <Empty text={copy.performanceEmpty} />}
  </article>;
}

function TopOpportunity({ project, locale, copy }: { project: WorkspaceProjectSummary | null; locale: string; copy: DashboardCopy }) {
  return <article className="relative overflow-hidden rounded-[1.7rem] border border-primary/20 bg-primary p-6 text-primary-foreground shadow-lg shadow-primary/15">
    <div className="absolute -right-16 -top-16 size-48 rounded-full border border-white/15" /><div className="absolute -bottom-14 right-9 size-36 rounded-full bg-white/10 blur-2xl" />
    <div className="relative flex h-full min-h-64 flex-col"><span className="flex size-10 items-center justify-center rounded-xl bg-white/15"><Sparkles size={19} /></span><p className="mt-6 text-xs font-bold uppercase tracking-[0.16em] text-primary-foreground/70">{copy.opportunityLabel}</p>
      {project ? <><h2 className="mt-2 text-2xl font-semibold tracking-tight">{project.project.name}</h2><p className="mt-2 text-sm text-primary-foreground/75">{attentionSummary(project, copy)}</p><div className="mt-auto flex items-end justify-between gap-4 pt-7"><div><p className="text-4xl font-semibold tabular-nums">{project.open_actions}</p><p className="mt-1 text-xs font-medium text-primary-foreground/70">{copy.openActions}</p></div><Link href={`/${locale}/projects/${project.project.id}/recommendations`} className="inline-flex size-10 items-center justify-center rounded-full bg-white text-primary shadow-sm transition hover:scale-105" aria-label={copy.openProject}><ArrowRight size={18} /></Link></div></> : <div className="mt-auto pt-7"><CheckCircle2 size={28} className="text-primary-foreground/80" /><p className="mt-3 max-w-xs text-sm leading-6 text-primary-foreground/80">{copy.opportunityEmpty}</p></div>}
    </div>
  </article>;
}

function Highlights({ leadingProject, mostImproved, focusProject, locale, copy }: { leadingProject: WorkspaceProjectSummary | null; mostImproved: WorkspaceProjectSummary | null; focusProject: WorkspaceProjectSummary | null; locale: string; copy: DashboardCopy }) {
  return <section className="grid gap-3 md:grid-cols-3"><Highlight icon={Sparkles} label={copy.leadingProject} project={leadingProject} value={leadingProject ? score(leadingProject.score) : "—"} locale={locale} copy={copy} /><Highlight icon={TrendingUp} label={copy.mostImproved} project={mostImproved} value={mostImproved?.score_delta !== null && mostImproved ? signed(mostImproved.score_delta) : "—"} locale={locale} copy={copy} positive /><Highlight icon={AlertTriangle} label={copy.focusNow} project={focusProject} value={focusProject ? String(focusProject.open_actions) : "—"} locale={locale} copy={copy} warning /></section>;
}

function Highlight({ icon: Icon, label, project, value, locale, copy, positive = false, warning = false }: { icon: LucideIcon; label: string; project: WorkspaceProjectSummary | null; value: string; locale: string; copy: DashboardCopy; positive?: boolean; warning?: boolean }) {
  const href = project ? `/${locale}/projects/${project.project.id}/${warning ? "recommendations" : "overview"}` : null;
  const content = <><span className={cn("flex size-9 shrink-0 items-center justify-center rounded-xl", warning ? "bg-amber-500/12 text-amber-600" : positive ? "bg-emerald-500/10 text-emerald-600" : "bg-primary/10 text-primary")}><Icon size={17} /></span><div className="min-w-0 flex-1"><p className="text-xs font-medium text-muted-foreground">{label}</p><p className="mt-1 truncate text-sm font-semibold">{project?.project.name ?? copy.noProjects}</p></div><span className={cn("text-xl font-semibold tabular-nums", warning ? "text-amber-600" : positive ? "text-emerald-600" : "text-primary")}>{value}</span>{href ? <ChevronRight size={16} className="text-muted-foreground transition-transform group-hover:translate-x-0.5" /> : null}</>;
  return href ? <Link href={href} className="group flex items-center gap-3 rounded-2xl border bg-card p-4 shadow-sm transition hover:-translate-y-0.5 hover:border-primary/35">{content}</Link> : <article className="flex items-center gap-3 rounded-2xl border bg-card p-4 shadow-sm">{content}</article>;
}

function CoverageMatrix({ projects, locale, copy }: { projects: WorkspaceProjectSummary[]; locale: string; copy: DashboardCopy }) {
  return <article className="rounded-[1.7rem] border bg-card p-5 shadow-sm md:p-6"><SectionTitle icon={FileText} title={copy.coverage} /><div className="mt-5 space-y-3">{projects.map((project) => <Link href={`/${locale}/projects/${project.project.id}/overview`} key={project.project.id} className="group flex items-center gap-4 rounded-2xl border p-4 transition hover:border-primary/35 hover:bg-muted/20"><div className="min-w-0 flex-1"><div className="flex items-center justify-between gap-3"><p className="truncate text-sm font-semibold group-hover:text-primary">{project.project.name}</p><span className="text-xs font-semibold text-muted-foreground">{percent(project.score_coverage)}</span></div><div className="mt-3 h-2 overflow-hidden rounded-full bg-muted"><div className={cn("h-full rounded-full", coverageTone(project.score_coverage))} style={{ width: `${project.score_coverage ?? 0}%` }} /></div></div><span className="hidden rounded-full bg-muted px-2.5 py-1 text-[11px] font-semibold text-muted-foreground sm:block">{coverageLabel(project.score_coverage, copy)}</span></Link>)}</div></article>;
}

function AttentionQueue({ projects, locale, copy }: { projects: WorkspaceProjectSummary[]; locale: string; copy: DashboardCopy }) {
  return <article className="rounded-[1.7rem] border bg-card p-5 shadow-sm md:p-6"><SectionTitle icon={AlertTriangle} title={copy.attentionLabel} />{projects.length ? <div className="mt-5 space-y-2">{projects.slice(0, 5).map((project) => <Link href={`/${locale}/projects/${project.project.id}/recommendations`} key={project.project.id} className="group flex items-center justify-between gap-3 rounded-2xl border px-4 py-3 transition hover:border-primary/35 hover:bg-muted/20"><div className="min-w-0"><p className="truncate text-sm font-semibold group-hover:text-primary">{project.project.name}</p><p className="mt-1 text-xs text-muted-foreground">{attentionSummary(project, copy)}</p></div><span className={cn("shrink-0 text-lg font-semibold tabular-nums", project.high_priority_actions ? "text-destructive" : "text-primary")}>{project.high_priority_actions || project.open_actions}</span></Link>)}</div> : <div className="mt-5 flex min-h-40 flex-col items-center justify-center rounded-2xl border border-dashed bg-emerald-500/[0.04] px-5 text-center"><CheckCircle2 size={24} className="text-emerald-600" /><p className="mt-3 text-sm font-semibold">{copy.emptyAttention}</p></div>}</article>;
}

function AllProjects({ projects, locale, copy }: { projects: WorkspaceProjectSummary[]; locale: string; copy: DashboardCopy }) {
  return <article className="overflow-hidden rounded-[1.7rem] border bg-card shadow-sm"><div className="flex flex-wrap items-end justify-between gap-3 border-b px-5 py-5 md:px-6"><SectionTitle icon={FolderKanban} title={copy.projects} /><span className="text-sm font-medium text-muted-foreground">{copy.projectCount({ count: projects.length })}</span></div><div className="divide-y">{projects.map((project) => <Link href={`/${locale}/projects/${project.project.id}/overview`} key={project.project.id} className="group grid gap-4 px-5 py-4 transition hover:bg-muted/25 md:grid-cols-[minmax(12rem,1.5fr)_5rem_7rem_8rem_auto] md:items-center md:px-6"><div className="min-w-0"><p className="truncate font-semibold group-hover:text-primary">{project.project.name}</p><p className="mt-1 truncate text-xs text-muted-foreground">{project.project.domain}</p></div><ProjectMetric label={copy.scoreLabel} value={score(project.score)} accent /><ProjectMetric label={copy.scoreChange} value={<Delta value={project.score_delta} copy={copy} compact />} /><ProjectMetric label={copy.coverage} value={percent(project.score_coverage)} /><ProjectMetric label={copy.openActions} value={project.open_actions || "—"} warning={Boolean(project.high_priority_actions)} /><ChevronRight className="hidden text-muted-foreground transition-transform group-hover:translate-x-0.5 md:block" size={18} /></Link>)}</div></article>;
}

function Metric({ icon: Icon, label, value, detail, tone }: { icon: LucideIcon; label: string; value: string; detail: React.ReactNode; tone: "default" | "primary" | "success" | "warning" }) {
  const toneClasses = { default: "bg-card", primary: "border-primary/25 bg-primary/[0.035]", success: "border-emerald-500/25 bg-emerald-500/[0.025]", warning: "border-amber-500/30 bg-amber-500/[0.025]" };
  const iconClasses = { default: "bg-muted text-muted-foreground", primary: "bg-primary/10 text-primary", success: "bg-emerald-500/10 text-emerald-600", warning: "bg-amber-500/10 text-amber-600" };
  return <article className={cn("rounded-2xl border p-5 shadow-sm", toneClasses[tone])}><span className={cn("flex size-9 items-center justify-center rounded-xl", iconClasses[tone])}><Icon size={17} /></span><p className="mt-4 text-xs font-medium text-muted-foreground">{label}</p><p className="mt-1 text-3xl font-semibold tracking-tight tabular-nums">{value}</p><div className="mt-2 min-h-4 text-xs text-muted-foreground">{detail}</div></article>;
}

function ScoreDial({ value, label }: { value: number | null; label: string }) {
  const progress = Math.max(0, Math.min(value ?? 0, 100));
  return <div className="flex items-center gap-3 rounded-2xl border bg-background/80 px-3 py-3 shadow-sm backdrop-blur"><div className="relative grid size-16 place-items-center rounded-full" style={{ background: `conic-gradient(hsl(var(--primary)) ${progress}%, hsl(var(--muted)) ${progress}% 100%)` }}><div className="grid size-12 place-items-center rounded-full bg-card text-sm font-bold tabular-nums">{score(value)}</div></div><span className="max-w-20 text-xs font-semibold leading-4 text-foreground">{label}</span></div>;
}

function SectionTitle({ icon: Icon, title }: { icon: LucideIcon; title: string }) { return <div className="flex items-center gap-3"><span className="flex size-9 items-center justify-center rounded-xl bg-primary/10 text-primary"><Icon size={17} /></span><h2 className="text-lg font-semibold tracking-tight">{title}</h2></div>; }
function ProjectMetric({ label, value, accent = false, warning = false }: { label: string; value: React.ReactNode; accent?: boolean; warning?: boolean }) { return <div><p className="text-[11px] font-medium uppercase tracking-wide text-muted-foreground md:hidden">{label}</p><div className={cn("mt-1 text-sm font-semibold tabular-nums md:mt-0", accent && "text-primary", warning && "text-amber-600")}>{value}</div></div>; }
function Delta({ value, copy, compact = false, badge = false }: { value: number | null; copy: DashboardCopy; compact?: boolean; badge?: boolean }) { if (value === null) return compact ? <span className="text-xs text-muted-foreground">—</span> : <span className="text-xs text-muted-foreground">{copy.noComparison}</span>; const positive = value > 0; const neutral = value === 0; const Icon = positive ? TrendingUp : TrendingDown; return <span className={cn("inline-flex items-center gap-1 text-xs font-semibold tabular-nums", neutral ? "text-muted-foreground" : positive ? "text-emerald-600" : "text-destructive", badge && "rounded-full border border-current/15 bg-background/80 px-3 py-1.5 shadow-sm")}>{!neutral ? <Icon size={compact ? 13 : 14} /> : null}{signed(value)}{compact ? "" : ` ${positive ? copy.scoreUp : copy.scoreDown}`}</span>; }
function EmptyWorkspace({ locale, copy }: { locale: string; copy: DashboardCopy }) { return <section className="rounded-[1.7rem] border border-dashed bg-card px-6 py-14 text-center shadow-sm"><span className="mx-auto flex size-12 items-center justify-center rounded-2xl bg-primary/10 text-primary"><FolderKanban size={22} /></span><h2 className="mt-5 text-2xl font-semibold tracking-tight">{copy.emptyWorkspaceTitle}</h2><p className="mx-auto mt-2 max-w-md text-sm leading-6 text-muted-foreground">{copy.emptyWorkspaceDescription}</p><Link href={`/${locale}/projects/new`} className="mt-6 inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-sm"><Plus size={16} />{copy.newProject}</Link></section>; }
function Empty({ text }: { text: string }) { return <div className="m-5 rounded-2xl border border-dashed bg-muted/20 p-6 text-sm text-muted-foreground">{text}</div>; }
function sortByAttention(projects: WorkspaceProjectSummary[]) { return projects.filter((project) => project.open_actions || project.urls_failed || project.pdfs_failed).sort((a, b) => attentionWeight(b) - attentionWeight(a)); }
function attentionWeight(project: WorkspaceProjectSummary) { return project.high_priority_actions * 100 + project.open_actions + project.urls_failed + project.pdfs_failed; }
function attentionSummary(project: WorkspaceProjectSummary, copy: DashboardCopy) { const failures = project.urls_failed + project.pdfs_failed; return failures ? copy.attentionWithFailures({ actions: project.open_actions, failures }) : `${project.open_actions} ${copy.openActions.toLowerCase()}`; }
function averageDelta(projects: WorkspaceProjectSummary[]) { const deltas = projects.flatMap((project) => project.score_delta === null ? [] : [project.score_delta]); return deltas.length ? deltas.reduce((sum, value) => sum + value, 0) / deltas.length : null; }
function coverageLabel(value: number | null, copy: DashboardCopy) { return value !== null && value >= 80 ? copy.coverageReady : percent(value); }
function coverageTone(value: number | null) { if (value !== null && value >= 80) return "bg-emerald-500"; if (value !== null && value >= 40) return "bg-primary"; return "bg-amber-500"; }
function score(value: number | null) { return value === null ? "—" : value.toFixed(1).replace(/\.0$/, ""); }
function percent(value: number | null) { return value === null ? "—" : `${Math.round(value)}%`; }
function signed(value: number) { return `${value > 0 ? "+" : ""}${value.toFixed(1)}`; }
