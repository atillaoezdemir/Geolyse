"use client";

import {
  AlertCircle,
  Check,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  CircleSlash2,
  ExternalLink,
  LoaderCircle,
  Play,
  RotateCcw,
  Search,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useMemo, useState } from "react";

import { listProjectTasks, triggerPageAnalysis, updateRecommendationTask } from "@/api/tasks";
import type {
  PageTask,
  PageWorkflowStatus,
  ProjectTaskList,
  RecommendationPriority,
  RecommendationStatus,
  RecommendationTask,
} from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { useProjects } from "@/hooks/use-project-data";
import { cn } from "@/lib/utils";

const FILTERS: PageWorkflowStatus[] = [
  "needs_attention",
  "not_analyzed",
  "analyzing",
  "completed",
  "dismissed",
  "failed",
];
const PAGE_SIZE = 50;
type TasksTranslator = ReturnType<typeof useTranslations>;

export default function TasksPage() {
  const t = useTranslations("tasks");
  const projects = useProjects();
  const [projectId, setProjectId] = useState<string>();
  const [filter, setFilter] = useState("all");
  const [sort, setSort] = useState("priority");
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [offset, setOffset] = useState(0);
  const [data, setData] = useState<ProjectTaskList | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [expandedPageId, setExpandedPageId] = useState<string | null>(null);
  const [pendingAction, setPendingAction] = useState<string | null>(null);

  useEffect(() => {
    if (!projectId && projects.data?.[0]) setProjectId(projects.data[0].id);
  }, [projectId, projects.data]);

  useEffect(() => {
    const timeout = window.setTimeout(() => {
      setDebouncedSearch(search.trim());
      setOffset(0);
    }, 300);
    return () => window.clearTimeout(timeout);
  }, [search]);

  const loadTasks = useCallback(async (quiet = false) => {
    if (!projectId) {
      setLoading(false);
      return;
    }
    if (!quiet) setLoading(true);
    setError(null);
    try {
      const result = await listProjectTasks(projectId, {
        status: filter,
        sort,
        search: debouncedSearch || undefined,
        limit: PAGE_SIZE,
        offset,
      });
      setData(result);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : t("load_error"));
    } finally {
      if (!quiet) setLoading(false);
    }
  }, [debouncedSearch, filter, offset, projectId, sort, t]);

  useEffect(() => { void loadTasks(); }, [loadTasks]);

  const hasActiveAnalysis = useMemo(
    () => data?.pages.some((page) => ["queued", "analyzing"].includes(page.analysis_status)),
    [data],
  );
  useEffect(() => {
    if (!hasActiveAnalysis) return;
    const timeout = window.setTimeout(() => void loadTasks(true), 5000);
    return () => window.clearTimeout(timeout);
  }, [hasActiveAnalysis, loadTasks, data]);

  async function updateTask(
    task: RecommendationTask,
    values: { status?: RecommendationStatus; priority?: RecommendationPriority },
  ) {
    if (!projectId) return;
    setPendingAction(task.id);
    setNotice(null);
    try {
      await updateRecommendationTask(projectId, task.id, values);
      await loadTasks(true);
    } catch {
      setNotice(t("update_error"));
    } finally {
      setPendingAction(null);
    }
  }

  async function analyze(page: PageTask) {
    if (!projectId) return;
    setPendingAction(page.page_id);
    setNotice(null);
    try {
      await triggerPageAnalysis(projectId, page.page_id);
      setNotice(t("analysis_queued"));
      await loadTasks(true);
    } catch {
      setNotice(t("analysis_error"));
    } finally {
      setPendingAction(null);
    }
  }

  if (projects.isLoading || (loading && !data)) {
    return <ResourceState loading error={null} />;
  }
  if (projects.error || error) {
    return <ResourceState loading={false} error={projects.error ?? error} onRetry={() => { projects.reload(); void loadTasks(); }} />;
  }
  if (!projects.data?.length || !projectId) {
    return <ResourceState loading={false} error={null} empty />;
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-bold text-foreground">{t("title")}</h1>
        <p className="mt-1 max-w-3xl text-sm text-muted-foreground">{t("subtitle")}</p>
      </header>

      {data && (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <Metric label={t("total_pages")} value={data.summary.total_pages} />
          <Metric label={t("needs_action")} value={data.summary.pages_requiring_action} />
          <Metric label={t("open_tasks")} value={data.summary.open_recommendations} />
          <Metric label={t("high_priority")} value={data.summary.high_priority_recommendations} />
        </div>
      )}

      <section className="space-y-4 border-y py-4">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
          <label className="grid gap-1 text-xs font-medium text-muted-foreground">
            {t("project")}
            <select
              value={projectId}
              onChange={(event) => { setProjectId(event.target.value); setOffset(0); }}
              className="h-10 min-w-48 rounded-md border bg-background px-3 text-sm text-foreground"
            >
              {projects.data.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}
            </select>
          </label>
          <label className="relative mt-auto flex h-10 flex-1 items-center">
            <Search className="absolute left-3 text-muted-foreground" size={16} />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder={t("search")}
              className="h-full w-full rounded-md border bg-background pl-9 pr-3 text-sm"
            />
          </label>
          <label className="grid gap-1 text-xs font-medium text-muted-foreground">
            {t("sort")}
            <select
              value={sort}
              onChange={(event) => { setSort(event.target.value); setOffset(0); }}
              className="h-10 rounded-md border bg-background px-3 text-sm text-foreground"
            >
              <option value="priority">{t("sort_priority")}</option>
              <option value="recommendations">{t("sort_recommendations")}</option>
              <option value="newest_analysis">{t("sort_newest")}</option>
              <option value="oldest_unresolved">{t("sort_oldest")}</option>
              <option value="title">{t("sort_title")}</option>
            </select>
          </label>
        </div>
        <div className="flex flex-wrap gap-2">
          {["all", ...FILTERS].map((value) => (
            <button
              key={value}
              type="button"
              onClick={() => { setFilter(value); setOffset(0); }}
              className={cn(
                "rounded-md border px-3 py-2 text-xs font-medium",
                filter === value ? "border-primary bg-primary text-primary-foreground" : "hover:bg-muted",
              )}
            >
              {t(value)}
            </button>
          ))}
        </div>
      </section>

      {notice && <p role="status" className="rounded-md border bg-muted px-4 py-3 text-sm">{notice}</p>}

      {!data?.summary.total_pages ? (
        <EmptyMessage text={t("no_pages")} />
      ) : !data.pages.length ? (
        <EmptyMessage text={t("no_results")} />
      ) : (
        <section className="divide-y border-y">
          {data.pages.map((page) => {
            const expanded = expandedPageId === page.page_id;
            return (
              <div key={page.page_id}>
                <div className="grid gap-4 py-4 lg:grid-cols-[minmax(0,1fr)_9rem_9rem_10rem_auto] lg:items-center">
                  <div className="min-w-0">
                    <p className="truncate font-medium">{page.title || new URL(page.url).hostname}</p>
                    <p className="mt-1 truncate text-xs text-muted-foreground">{page.url}</p>
                    <p className="mt-2 text-xs text-muted-foreground">
                      {page.open_recommendation_count} {t("open")} · {page.recommendation_count} {t("recommendations")}
                    </p>
                  </div>
                  <StatusBadge status={page.workflow_status} t={t} />
                  <PriorityBadge priority={page.highest_priority} t={t} />
                  <div className="text-xs text-muted-foreground">
                    <p>{t("last_analyzed")}</p>
                    <p className="mt-1 text-foreground">{formatTimestamp(page.last_analyzed_at)}</p>
                  </div>
                  <div className="flex items-center justify-end gap-2">
                    {(["not_analyzed", "failed"].includes(page.analysis_status)) && (
                      <button
                        type="button"
                        disabled={pendingAction === page.page_id || page.crawl_status !== "done"}
                        onClick={() => void analyze(page)}
                        className="inline-flex items-center gap-2 rounded-md bg-primary px-3 py-2 text-xs font-medium text-primary-foreground disabled:opacity-50"
                      >
                        {pendingAction === page.page_id ? <LoaderCircle className="animate-spin" size={14} /> : <Play size={14} />}
                        {pendingAction === page.page_id ? t("analyzing_action") : t("analyze")}
                      </button>
                    )}
                    <a href={page.url} target="_blank" rel="noreferrer" title={t("open_page")} className="inline-flex size-9 items-center justify-center rounded-md border hover:bg-muted"><ExternalLink size={15} /></a>
                    <button
                      type="button"
                      title={expanded ? t("hide_details") : t("show_details")}
                      onClick={() => setExpandedPageId(expanded ? null : page.page_id)}
                      className="inline-flex size-9 items-center justify-center rounded-md border hover:bg-muted"
                    >
                      {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                    </button>
                  </div>
                </div>
                {expanded && (
                  <div className="border-t bg-muted/20 px-4 py-5">
                    {!page.recommendations.length ? <p className="text-sm text-muted-foreground">{t("no_recommendations")}</p> : (
                      <div className="divide-y">
                        {page.recommendations.map((task) => (
                          <RecommendationRow key={task.id} task={task} pending={pendingAction === task.id} t={t} onUpdate={updateTask} />
                        ))}
                      </div>
                    )}
                    {page.analysis_error && <p className="mt-4 flex items-center gap-2 text-sm text-destructive"><AlertCircle size={15} />{page.analysis_error}</p>}
                  </div>
                )}
              </div>
            );
          })}
        </section>
      )}

      {data && data.total > PAGE_SIZE && (
        <div className="flex items-center justify-end gap-2">
          <button title="Previous" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))} className="inline-flex size-9 items-center justify-center rounded-md border disabled:opacity-40"><ChevronLeft size={16} /></button>
          <span className="text-xs text-muted-foreground">{offset + 1}–{Math.min(offset + PAGE_SIZE, data.total)} / {data.total}</span>
          <button title="Next" disabled={offset + PAGE_SIZE >= data.total} onClick={() => setOffset(offset + PAGE_SIZE)} className="inline-flex size-9 items-center justify-center rounded-md border disabled:opacity-40"><ChevronRight size={16} /></button>
        </div>
      )}
    </div>
  );
}

function RecommendationRow({ task, pending, t, onUpdate }: { task: RecommendationTask; pending: boolean; t: TasksTranslator; onUpdate: (task: RecommendationTask, values: { status?: RecommendationStatus; priority?: RecommendationPriority }) => Promise<void> }) {
  return (
    <div className="grid gap-4 py-4 lg:grid-cols-[minmax(0,1fr)_8rem_auto] lg:items-start">
      <div><p className={cn("text-sm", task.status !== "open" && "text-muted-foreground line-through")}>{task.description}</p>{task.reason && <div className="mt-2"><p className="text-xs font-medium">{t("why")}</p><p className="mt-1 text-xs leading-5 text-muted-foreground">{task.reason}</p></div>}</div>
      <select aria-label={t("priority")} value={task.priority} disabled={pending} onChange={(event) => void onUpdate(task, { priority: event.target.value as RecommendationPriority })} className="h-9 rounded-md border bg-background px-2 text-xs"><option value="low">{t("low")}</option><option value="medium">{t("medium")}</option><option value="high">{t("high")}</option></select>
      <div className="flex flex-wrap justify-end gap-2">
        {pending ? <LoaderCircle className="mt-2 animate-spin" size={16} /> : task.status === "open" ? <><button onClick={() => void onUpdate(task, { status: "done" })} className="inline-flex items-center gap-1 rounded-md border px-3 py-2 text-xs hover:bg-muted"><Check size={14} />{t("done")}</button><button onClick={() => void onUpdate(task, { status: "dismissed" })} className="inline-flex items-center gap-1 rounded-md border px-3 py-2 text-xs hover:bg-muted"><CircleSlash2 size={14} />{t("dismiss")}</button></> : <button onClick={() => void onUpdate(task, { status: "open" })} className="inline-flex items-center gap-1 rounded-md border px-3 py-2 text-xs hover:bg-muted"><RotateCcw size={14} />{t("reopen")}</button>}
      </div>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: number }) { return <div className="rounded-lg border p-4"><p className="text-xs text-muted-foreground">{label}</p><p className="mt-2 text-2xl font-semibold">{value}</p></div>; }
function EmptyMessage({ text }: { text: string }) { return <div className="border-y py-12 text-center text-sm text-muted-foreground">{text}</div>; }
function StatusBadge({ status, t }: { status: PageWorkflowStatus; t: TasksTranslator }) { const tone = status === "needs_attention" || status === "failed" ? "border-amber-500/40 text-amber-700 dark:text-amber-300" : status === "completed" ? "border-emerald-500/40 text-emerald-700 dark:text-emerald-300" : "text-muted-foreground"; return <span className={cn("w-fit rounded-full border px-2.5 py-1 text-xs", tone)}>{t(status)}</span>; }
function PriorityBadge({ priority, t }: { priority: RecommendationPriority | null; t: TasksTranslator }) { return priority ? <span className={cn("w-fit rounded-full border px-2.5 py-1 text-xs", priority === "high" && "border-red-500/40 text-red-700 dark:text-red-300")}>{t(priority)}</span> : <span className="text-xs text-muted-foreground">—</span>; }
