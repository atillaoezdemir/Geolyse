"use client";

import { useCallback, useMemo, useState } from "react";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import {
  AlertCircle,
  AlertTriangle,
  ArrowUpDown,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  CircleSlash2,
  Clock,
  Code2,
  Copy,
  Download,
  ExternalLink,
  FileCode,
  Filter,
  Layers,
  Lightbulb,
  LoaderCircle,
  MapPin,
  Play,
  RotateCcw,
  Search,
  Sparkles,
  Zap,
} from "lucide-react";
import Link from "next/link";

import { listProjectTasks, triggerPageAnalysis, updateRecommendationTask } from "@/api/tasks";
import type {
  PageTask,
  RecommendationPriority,
  RecommendationStatus,
  RecommendationTask,
} from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { AppSelect } from "@/components/ui/app-select";
import { useProjectAnalysis } from "@/hooks/use-project-data";
import { useResource } from "@/hooks/use-resource";
import { useCopilot } from "@/hooks/use-copilot";
import { cn } from "@/lib/utils";
import { activeRunFromError } from "@/lib/pipeline-runs";

type QuickTab = "all" | "quick_wins" | "needs_attention" | "needs_verification" | "resolved";

export default function ProjectRecommendationsPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const t = useTranslations("tasks");
  const { askQuestion } = useCopilot();
  const analysis = useProjectAnalysis(id);
  const isDe = locale === "de";

  const [activeTab, setActiveTab] = useState<QuickTab>("all");
  const [selectedCategory, setSelectedCategory] = useState<string>("all");
  const [selectedPriority, setSelectedPriority] = useState<string>("all");
  const [sort, setSort] = useState("priority");
  const [search, setSearch] = useState("");

  // Single Accordion mode: only one page expanded at a time to keep view clean & concise
  const [expandedPageId, setExpandedPageId] = useState<string | null>(null);
  const [expandedSolutions, setExpandedSolutions] = useState<Set<string>>(new Set());
  const [pendingAction, setPendingAction] = useState<string | null>(null);
  const [copiedTaskId, setCopiedTaskId] = useState<string | null>(null);
  const [notice, setNotice] = useState<{ message: string; type: "success" | "error" | "info" } | null>(null);

  // Modal dialog states
  const [reanalyzeTargetPage, setReanalyzeTargetPage] = useState<PageTask | null>(null);
  const [dismissTargetTask, setDismissTargetTask] = useState<RecommendationTask | null>(null);

  const loadTasks = useCallback(
    () =>
      listProjectTasks(id, {
        sort,
        search: search.trim() || undefined,
        limit: 100,
      }),
    [id, search, sort],
  );

  const tasks = useResource(loadTasks, Boolean(id));

  const allPages = useMemo(() => tasks.data?.pages || [], [tasks.data?.pages]);
  const quickWinPageCount = useMemo(
    () =>
      allPages.filter((page) =>
        page.recommendations.some(
          (recommendation) =>
            recommendation.status === "open" && isHighPriorityRecommendation(recommendation),
        ),
      ).length,
    [allPages],
  );
  const highPriorityRecommendationCount = useMemo(
    () =>
      allPages.flatMap((page) => page.recommendations).filter(
        (recommendation) =>
          recommendation.status === "open" && isHighPriorityRecommendation(recommendation),
      ).length,
    [allPages],
  );

  // Categorize pages & tasks according to active tab and filters
  const filteredPages = useMemo(() => {
    return allPages.filter((page) => {
      // Tab filtering
      if (activeTab === "quick_wins") {
        const hasHighPriority = page.recommendations.some(
          (recommendation) =>
            recommendation.status === "open" && isHighPriorityRecommendation(recommendation),
        );
        if (!hasHighPriority) return false;
      } else if (activeTab === "needs_attention") {
        if (page.workflow_status !== "needs_attention" && page.open_recommendation_count === 0) {
          return false;
        }
      } else if (activeTab === "needs_verification") {
        if (page.analysis_status === "not_analyzed" || page.workflow_status === "completed") {
          return true;
        }
        return false;
      } else if (activeTab === "resolved") {
        const hasResolved = page.recommendations.some(
          (r) => r.status === "done" || r.status === "dismissed",
        );
        if (!hasResolved && page.open_recommendation_count > 0) return false;
      }

      // Priority filter
      if (selectedPriority !== "all") {
        const matchesPriority = page.recommendations.some(
          (r) => r.priority === selectedPriority || inferPriority(r.description, r.reason) === selectedPriority,
        );
        if (!matchesPriority) return false;
      }

      // Category filter
      if (selectedCategory !== "all") {
        const matchesCategory = page.recommendations.some(
          (r) => inferCategory(r.description, r.reason) === selectedCategory,
        );
        if (!matchesCategory) return false;
      }

      return true;
    });
  }, [allPages, activeTab, selectedPriority, selectedCategory]);

  function scrollToTarget(elementId: string) {
    const element = document.getElementById(elementId);
    if (!element) return;
    const main = element.closest("main") || document.querySelector("main");
    if (main) {
      const mainRect = main.getBoundingClientRect();
      const elementRect = element.getBoundingClientRect();
      const targetTop = elementRect.top - mainRect.top + main.scrollTop - 24;
      main.scrollTo({ top: Math.max(0, targetTop), behavior: "smooth" });
    } else {
      element.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  const togglePageExpand = (pageId: string) => {
    const isOpening = expandedPageId !== pageId;
    setExpandedPageId(isOpening ? pageId : null);

    // Scroll directly to the TOP of the opened page card inside main container
    if (isOpening) {
      requestAnimationFrame(() => {
        setTimeout(() => {
          scrollToTarget(`page-card-${pageId}`);
        }, 60);
      });
    }
  };

  const toggleSolutionExpand = (taskId: string) => {
    setExpandedSolutions((prev) => {
      const next = new Set(prev);
      const isOpening = !next.has(taskId);
      if (isOpening) {
        next.add(taskId);
        // Scroll directly to the TOP of the task card when solution opens
        requestAnimationFrame(() => {
          setTimeout(() => {
            scrollToTarget(`task-card-${taskId}`);
          }, 60);
        });
      } else {
        next.delete(taskId);
      }
      return next;
    });
  };

  const handleCopy = (taskId: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedTaskId(taskId);
    setTimeout(() => setCopiedTaskId(null), 2500);
  };

  async function updateTask(
    task: RecommendationTask,
    values: { status?: RecommendationStatus; priority?: RecommendationPriority; dismissal_reason?: string },
  ) {
    setPendingAction(task.id);
    setNotice(null);

    // Optimistic UI update: instantly reflect status, priority and summary counts
    tasks.mutate((prev) => {
      if (!prev) return prev;
      let deltaOpen = 0;
      let deltaDone = 0;
      let deltaDismissed = 0;
      let deltaHighOpen = 0;

      if (values.status && values.status !== task.status) {
        if (task.status === "open") deltaOpen -= 1;
        if (task.status === "done") deltaDone -= 1;
        if (task.status === "dismissed") deltaDismissed -= 1;

        if (values.status === "open") deltaOpen += 1;
        if (values.status === "done") deltaDone += 1;
        if (values.status === "dismissed") deltaDismissed += 1;

        const isHigh = (values.priority || task.priority) === "high";
        if (isHigh) {
          if (task.status === "open" && values.status !== "open") deltaHighOpen -= 1;
          if (task.status !== "open" && values.status === "open") deltaHighOpen += 1;
        }
      }

      const updatedPages = prev.pages.map((p) => {
        if (!p.recommendations.some((r) => r.id === task.id)) return p;
        const updatedRecs = p.recommendations.map((r) =>
          r.id === task.id ? { ...r, ...values } : r,
        );
        return {
          ...p,
          recommendations: updatedRecs,
          open_recommendation_count: updatedRecs.filter((r) => r.status === "open").length,
          done_recommendation_count: updatedRecs.filter((r) => r.status === "done").length,
          dismissed_recommendation_count: updatedRecs.filter((r) => r.status === "dismissed").length,
        };
      });

      return {
        ...prev,
        summary: {
          ...prev.summary,
          open_recommendations: Math.max(0, prev.summary.open_recommendations + deltaOpen),
          completed_recommendations: Math.max(0, prev.summary.completed_recommendations + deltaDone),
          dismissed_recommendations: Math.max(0, prev.summary.dismissed_recommendations + deltaDismissed),
          high_priority_recommendations: Math.max(0, prev.summary.high_priority_recommendations + deltaHighOpen),
        },
        pages: updatedPages,
      };
    });

    try {
      await updateRecommendationTask(id, task.id, values);
      tasks.reload();
    } catch {
      tasks.reload();
      setNotice({ message: t("update_error"), type: "error" });
      setTimeout(() => setNotice(null), 5000);
    } finally {
      setPendingAction(null);
      setDismissTargetTask(null);
    }
  }

  async function executeReanalyze(page: PageTask) {
    setPendingAction(page.page_id);
    setNotice(null);
    try {
      await triggerPageAnalysis(id, page.page_id);
      setNotice({ message: t("analysis_queued"), type: "success" });
      await tasks.reload();
      setTimeout(() => setNotice(null), 4000);
    } catch (reason) {
      const activeRun = activeRunFromError(reason);
      setNotice({
        message: activeRun ? t("analysis_already_active") : t("analysis_error"),
        type: activeRun ? "info" : "error",
      });
    } finally {
      setPendingAction(null);
      setReanalyzeTargetPage(null);
    }
  }

  const exportCSV = () => {
    if (!tasks.data) return;
    const rows = [
      ["Page Title", "URL", "Priority", "Effort", "Status", "GEO Category", "Recommendation", "Why It Matters", "Last Analyzed"],
    ];

    tasks.data.pages.forEach((page) => {
      page.recommendations.forEach((rec) => {
        const cat = inferCategory(rec.description, rec.reason);
        const effort = inferEffort(cat, rec.description);
        const effPriority = rec.priority === "medium" ? inferPriority(rec.description, rec.reason) : rec.priority;
        rows.push([
          `"${(page.title || "Untitled").replace(/"/g, '""')}"`,
          `"${page.url}"`,
          `"${effPriority}"`,
          `"${effort.label}"`,
          `"${rec.status}"`,
          `"${cat}"`,
          `"${rec.description.replace(/"/g, '""')}"`,
          `"${(rec.reason || "").replace(/"/g, '""')}"`,
          `"${page.last_analyzed_at || ""}"`,
        ]);
      });
    });

    const csvContent = "data:text/csv;charset=utf-8," + rows.map((e) => e.join(",")).join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `geolyse-recommendations-${analysis.data?.project.domain || "export"}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  if (analysis.isLoading || tasks.isLoading || analysis.error || tasks.error || !analysis.data || !tasks.data) {
    return (
      <ResourceState
        loading={analysis.isLoading || tasks.isLoading}
        error={analysis.error || tasks.error}
        onRetry={() => {
          analysis.reload();
          tasks.reload();
        }}
      />
    );
  }

  const { project } = analysis.data;
  const summary = tasks.data.summary;
  const totalRecs = summary.open_recommendations + summary.completed_recommendations + summary.dismissed_recommendations;
  const resolutionRate = totalRecs > 0 ? Math.round(((summary.completed_recommendations + summary.dismissed_recommendations) / totalRecs) * 100) : 0;

  return (
    <div className="w-full max-w-full space-y-6 pb-12 overflow-x-hidden">
      {/* Re-analyze Confirmation Modal */}
      <ConfirmDialog
        isOpen={Boolean(reanalyzeTargetPage)}
        onClose={() => setReanalyzeTargetPage(null)}
        onConfirm={() => {
          if (reanalyzeTargetPage) void executeReanalyze(reanalyzeTargetPage);
        }}
        isLoading={Boolean(reanalyzeTargetPage && pendingAction === reanalyzeTargetPage.page_id)}
        title={t("reanalyze_confirm_title")}
        description={t("reanalyze_confirm_desc")}
        confirmLabel={t("reanalyze_page")}
        cancelLabel={t("dismiss")}
        tone="primary"
      />

      {/* Dismiss Recommendation Modal */}
      <ConfirmDialog
        isOpen={Boolean(dismissTargetTask)}
        onClose={() => setDismissTargetTask(null)}
        onConfirm={() => {
          if (dismissTargetTask) {
            void updateTask(dismissTargetTask, { status: "dismissed" });
          }
        }}
        isLoading={Boolean(dismissTargetTask && pendingAction === dismissTargetTask.id)}
        title={t("dismiss_confirm_title")}
        description={t("dismiss_confirm_desc")}
        confirmLabel={t("dismiss")}
        cancelLabel={t("open")}
        tone="warning"
      />

      {/* Header Banner */}
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="flex flex-wrap items-start justify-between gap-5">
          <div>
            <p className="text-sm font-semibold text-primary">{project.domain}</p>
            <h1 className="mt-1 text-3xl font-semibold tracking-tight">{t("title")}</h1>
            <p className="mt-2 max-w-3xl text-sm text-muted-foreground leading-relaxed">
              {t("subtitle")}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={exportCSV}
              className="inline-flex items-center gap-2 rounded-xl border border-border bg-background px-4 py-2.5 text-xs font-semibold text-foreground transition-colors hover:bg-muted cursor-pointer shadow-sm"
            >
              <Download size={14} className="text-muted-foreground" />
              {t("export_csv")}
            </button>
            <Link
              href={`/${locale}/projects/${id}/research`}
              className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-xs font-semibold text-primary-foreground transition-opacity hover:opacity-90 shadow-sm"
            >
              <BookOpen size={14} />
              {t("view_in_research")}
            </Link>
          </div>
        </div>

        {/* Executive KPI Summary Cards */}
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            icon={AlertTriangle}
            label={t("open_tasks")}
            value={summary.open_recommendations}
            subtext={`${highPriorityRecommendationCount} ${t("high_priority")}`}
            tone={highPriorityRecommendationCount > 0 ? "danger" : "default"}
          />
          <KpiCard
            icon={Layers}
            label={t("needs_action")}
            value={summary.pages_requiring_action}
            subtext={`${summary.total_pages} ${t("total_pages")}`}
            tone="warning"
          />
          <KpiCard
            icon={CheckCircle2}
            label={t("resolved_tasks")}
            value={summary.completed_recommendations + summary.dismissed_recommendations}
            subtext={`${summary.completed_recommendations} ${t("completed")} · ${summary.dismissed_recommendations} ${t("dismissed")}`}
            tone="success"
          />
          <div className="rounded-2xl border bg-card p-5 shadow-sm space-y-3">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-muted-foreground">{t("resolution_rate")}</span>
              <span className="text-emerald-600 dark:text-emerald-400 font-bold">{resolutionRate}%</span>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
              <div
                className="h-full rounded-full bg-emerald-500 transition-all duration-500"
                style={{ width: `${resolutionRate}%` }}
              />
            </div>
            <p className="text-[11px] text-muted-foreground">
              {summary.open_recommendations === 0
                ? "All recommendations have been addressed!"
                : `${summary.open_recommendations} recommendations remaining to boost GEO score.`}
            </p>
          </div>
        </div>
      </header>

      {/* Quick Filter Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b pb-2">
        <TabButton
          active={activeTab === "all"}
          onClick={() => setActiveTab("all")}
          label={t("all")}
          count={allPages.length}
        />
        <TabButton
          active={activeTab === "quick_wins"}
          onClick={() => setActiveTab("quick_wins")}
          label={t("quick_wins")}
          icon={Zap}
          highlight
          count={quickWinPageCount}
        />
        <TabButton
          active={activeTab === "needs_attention"}
          onClick={() => setActiveTab("needs_attention")}
          label={t("needs_attention")}
          count={summary.pages_requiring_action}
        />
        <TabButton
          active={activeTab === "needs_verification"}
          onClick={() => setActiveTab("needs_verification")}
          label={t("needs_verification")}
        />
        <TabButton
          active={activeTab === "resolved"}
          onClick={() => setActiveTab("resolved")}
          label={t("resolved_archive")}
          count={summary.completed_recommendations + summary.dismissed_recommendations}
        />
      </div>

      {/* Refinement Toolbar */}
      <section className="flex flex-col gap-3 rounded-3xl border bg-card p-4 shadow-sm md:flex-row md:items-center">
        <label className="relative flex-1">
          <span className="sr-only">{t("search")}</span>
          <Search className="absolute left-3.5 top-3 text-muted-foreground" size={16} />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder={t("search")}
            className="w-full rounded-xl border border-input bg-background pl-10 pr-4 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
          />
        </label>

        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2">
            <Filter size={14} className="text-muted-foreground" />
            <AppSelect value={selectedCategory} onValueChange={setSelectedCategory} buttonClassName="py-2 text-xs font-semibold" options={[{ value: "all", label: t("filter_all_categories") }, { value: "schema", label: t("category_schema") }, { value: "citations", label: t("category_citation") }, { value: "content", label: t("category_content") }, { value: "structure", label: t("category_structure") }]} />
          </div>

          <AppSelect value={selectedPriority} onValueChange={setSelectedPriority} buttonClassName="py-2 text-xs font-semibold" options={[{ value: "all", label: `${t("priority")}: ${t("all")}` }, { value: "high", label: `${t("priority")}: ${t("high")}` }, { value: "medium", label: `${t("priority")}: ${t("medium")}` }, { value: "low", label: `${t("priority")}: ${t("low")}` }]} />

          <div className="flex items-center gap-2">
            <ArrowUpDown size={14} className="text-muted-foreground" />
            <AppSelect value={sort} onValueChange={setSort} buttonClassName="py-2 text-xs font-semibold" options={[{ value: "priority", label: t("sort_priority") }, { value: "recommendations", label: t("sort_recommendations") }, { value: "newest_analysis", label: t("sort_newest") }, { value: "oldest_unresolved", label: t("sort_oldest") }, { value: "title", label: t("sort_title") }]} />
          </div>
        </div>
      </section>

      {/* Notice Banner */}
      {notice && (
        <div
          role="status"
          className={cn(
            "flex items-center gap-3 rounded-2xl border p-4 text-sm font-medium animate-in fade-in-0",
            notice.type === "success"
              ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-800 dark:text-emerald-200"
              : notice.type === "error"
                ? "border-destructive/30 bg-destructive/10 text-destructive"
                : "border-primary/30 bg-primary/10 text-primary",
          )}
        >
          {notice.type === "success" ? (
            <CheckCircle2 size={18} className="shrink-0 text-emerald-600" />
          ) : notice.type === "error" ? (
            <AlertCircle size={18} className="shrink-0 text-destructive" />
          ) : (
            <Sparkles size={18} className="shrink-0 text-primary" />
          )}
          <span>{notice.message}</span>
        </div>
      )}

      {/* Pages and Actionable Tasks List */}
      <section className="overflow-hidden rounded-3xl border bg-card shadow-sm w-full min-w-0">
        {filteredPages.length ? (
          <div className="divide-y divide-border">
            {filteredPages.map((page) => {
              const isExpanded = expandedPageId === page.page_id;
              const pathPart = extractPath(page.url);

              return (
                <article
                  key={page.page_id}
                  id={`page-card-${page.page_id}`}
                  className="transition-colors hover:bg-muted/20 w-full min-w-0"
                >
                  {/* Page Summary Header Row */}
                  <div className="flex flex-col gap-4 p-6 lg:flex-row lg:items-center lg:justify-between w-full min-w-0">
                    <div className="flex items-start gap-4 min-w-0 flex-1">
                      <div className="pt-1 shrink-0">
                        <PageStatusIcon status={page.workflow_status} />
                      </div>
                      <div className="min-w-0 space-y-1 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <h2 className="truncate text-base font-semibold text-foreground">
                            {page.title || pathPart}
                          </h2>
                          <a
                            href={page.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 rounded-md bg-muted px-2 py-0.5 text-xs text-muted-foreground hover:text-foreground transition-colors max-w-full truncate"
                          >
                            <span className="truncate">{pathPart}</span>
                            <ExternalLink size={11} className="shrink-0" />
                          </a>
                        </div>

                        <p className="truncate text-xs text-muted-foreground">{page.url}</p>

                        <div className="flex flex-wrap items-center gap-3 pt-1 text-xs text-muted-foreground">
                          <span className="inline-flex items-center gap-1.5 font-medium text-foreground">
                            <Layers size={13} className="text-primary" />
                            {page.open_recommendation_count} {t("open")} / {page.recommendation_count} {t("recommendations")}
                          </span>
                          <span>•</span>
                          <span>
                            {t("last_analyzed")}:{" "}
                            <strong className="font-semibold text-foreground">
                              {formatTimestamp(page.last_analyzed_at)}
                            </strong>
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* Action Bar */}
                    <div className="flex items-center gap-2.5 self-end lg:self-center shrink-0">
                      <button
                        type="button"
                        disabled={pendingAction === page.page_id || page.crawl_status !== "done"}
                        onClick={() => setReanalyzeTargetPage(page)}
                        className="inline-flex items-center gap-2 rounded-xl bg-primary/10 text-primary border border-primary/20 px-3.5 py-2 text-xs font-semibold hover:bg-primary hover:text-primary-foreground transition-colors disabled:opacity-50 cursor-pointer shadow-sm"
                      >
                        {pendingAction === page.page_id ? (
                          <LoaderCircle className="animate-spin" size={13} />
                        ) : (
                          <Play size={13} className="fill-current" />
                        )}
                        {t("reanalyze_page")}
                      </button>

                      <Link
                        href={`/${locale}/projects/${id}/research/pages/${page.page_id}`}
                        className="inline-flex items-center gap-1 rounded-xl border border-border bg-background px-3 py-2 text-xs font-semibold text-muted-foreground hover:text-foreground transition-colors"
                        title={t("view_in_research")}
                      >
                        <BookOpen size={13} />
                        <span className="hidden sm:inline">{t("open_page")}</span>
                      </Link>

                      <button
                        type="button"
                        onClick={() => togglePageExpand(page.page_id)}
                        className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-border bg-background text-muted-foreground hover:text-foreground hover:bg-muted transition-colors cursor-pointer"
                        title={isExpanded ? t("hide_details") : t("show_details")}
                      >
                        {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                      </button>
                    </div>
                  </div>

                  {/* Expanded Recommendation Cards (Exclusive Single Accordion) */}
                  {isExpanded && (
                    <div className="border-t bg-muted/15 p-4 sm:p-6 space-y-4 w-full min-w-0">
                      {page.recommendations.length ? (
                        <div className="grid gap-4 w-full min-w-0">
                          {page.recommendations.map((rec) => {
                            const isSolutionOpen = expandedSolutions.has(rec.id);
                            const category = inferCategory(rec.description, rec.reason);
                            const effectivePriority = rec.priority === "medium" ? inferPriority(rec.description, rec.reason) : rec.priority;
                            const effort = inferEffort(category, rec.description);
                            const solutionDraft = generateSolutionSnippet(page.title || pathPart, rec.description, category, isDe);

                            return (
                              <div
                                key={rec.id}
                                id={`task-card-${rec.id}`}
                                className={cn(
                                  "w-full min-w-0 max-w-full rounded-2xl border bg-card p-5 shadow-sm space-y-4 transition-all",
                                  rec.status === "done" && "border-emerald-500/20 bg-emerald-500/5 opacity-80",
                                  rec.status === "dismissed" && "opacity-60 bg-muted/40",
                                  effectivePriority === "high" && rec.status === "open" && "border-red-500/30",
                                )}
                              >
                                <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between w-full min-w-0">
                                  <div className="min-w-0 flex-1 space-y-2.5 break-words">
                                    <div className="flex flex-wrap items-center gap-2">
                                      <CategoryBadge category={category} t={t} />
                                      <PriorityPill priority={effectivePriority} t={t} />
                                      <EffortBadge effort={effort} locale={locale} />
                                      {rec.status !== "open" && (
                                        <span className="rounded-md bg-muted px-2 py-0.5 text-[11px] font-semibold text-muted-foreground uppercase">
                                          {rec.status}
                                        </span>
                                      )}
                                    </div>

                                    <h3
                                      className={cn(
                                        "break-words text-sm font-semibold leading-snug text-foreground",
                                        rec.status !== "open" && "line-through text-muted-foreground",
                                      )}
                                    >
                                      {rec.description}
                                    </h3>

                                    {rec.reason && (
                                      <p className="break-words text-xs text-muted-foreground leading-relaxed">
                                        <strong className="text-foreground/80 font-medium">{t("why")}:</strong> {rec.reason}
                                      </p>
                                    )}
                                  </div>

                                  {/* Task Status Actions */}
                                  <div className="flex flex-wrap items-center gap-2 self-start shrink-0 pt-1">
                                    <AppSelect ariaLabel={t("priority")} value={effectivePriority} disabled={pendingAction === rec.id} onValueChange={(priority) => void updateTask(rec, { priority: priority as RecommendationPriority })} buttonClassName="rounded-lg px-2.5 py-1.5 text-xs font-semibold" options={[{ value: "high", label: t("high") }, { value: "medium", label: t("medium") }, { value: "low", label: t("low") }]} />

                                    {pendingAction === rec.id ? (
                                      <div className="p-2">
                                        <LoaderCircle className="animate-spin text-primary" size={16} />
                                      </div>
                                    ) : rec.status === "open" ? (
                                      <>
                                        <button
                                          type="button"
                                          onClick={() => void updateTask(rec, { status: "done" })}
                                          className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3 py-1.5 text-xs font-semibold text-emerald-700 dark:text-emerald-300 hover:bg-emerald-500 hover:text-white transition cursor-pointer shadow-sm"
                                        >
                                          <Check size={13} />
                                          {t("done")}
                                        </button>
                                        <button
                                          type="button"
                                          onClick={() => setDismissTargetTask(rec)}
                                          className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-background px-3 py-1.5 text-xs font-semibold text-muted-foreground hover:bg-muted hover:text-foreground transition cursor-pointer"
                                        >
                                          <CircleSlash2 size={13} />
                                          {t("dismiss")}
                                        </button>
                                      </>
                                    ) : (
                                      <button
                                        type="button"
                                        onClick={() => void updateTask(rec, { status: "open" })}
                                        className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-background px-3 py-1.5 text-xs font-semibold text-muted-foreground hover:bg-muted hover:text-foreground transition cursor-pointer"
                                      >
                                        <RotateCcw size={13} />
                                        {t("reopen")}
                                      </button>
                                    )}

                                    <button
                                      type="button"
                                      onClick={() => askQuestion(`How can I resolve this recommendation: "${rec.description}"? Explain step-by-step with practical examples.`, true)}
                                      className="inline-flex items-center gap-1.5 rounded-xl border border-primary/30 bg-primary/10 px-3 py-1.5 text-xs font-semibold text-primary hover:bg-primary hover:text-primary-foreground transition cursor-pointer shadow-2xs"
                                      title="Ask GEObot how to fix this"
                                    >
                                      <Sparkles size={13} />
                                      Ask GEObot
                                    </button>
                                  </div>
                                </div>

                                {/* AI Solution Assistant Toggle */}
                                <div className="border-t pt-3 w-full min-w-0">
                                  <button
                                    type="button"
                                    onClick={() => toggleSolutionExpand(rec.id)}
                                    className="inline-flex items-center gap-2 text-xs font-semibold text-primary hover:underline cursor-pointer"
                                  >
                                    <Sparkles size={13} />
                                    {isSolutionOpen ? t("hide_ai_solution") : t("view_ai_solution")}
                                    {isSolutionOpen ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
                                  </button>

                                  {/* Redesigned Sleek Implementation & Action Box */}
                                  {isSolutionOpen && (
                                    <div
                                      id={`task-solution-${rec.id}`}
                                      className="mt-3.5 rounded-2xl border border-primary/25 bg-gradient-to-br from-primary/[0.04] via-card to-background p-4 sm:p-5 space-y-4 animate-in fade-in-0 duration-200 w-full min-w-0 overflow-hidden shadow-sm"
                                    >
                                      {/* Header with Type & Target Location */}
                                      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border/60 pb-3">
                                        <div className="flex flex-wrap items-center gap-2">
                                          <span className="inline-flex items-center gap-1.5 rounded-lg bg-primary/10 px-2.5 py-1 text-xs font-semibold text-primary">
                                            <Sparkles size={13} />
                                            {isDe ? "AI-Lösungsassistent" : "AI Solution Assistant"}
                                          </span>
                                          <span className="inline-flex items-center gap-1 rounded-lg border bg-background px-2 py-0.5 text-[11px] font-medium text-muted-foreground">
                                            <FileCode size={12} className="text-primary" />
                                            {solutionDraft.type}
                                          </span>
                                        </div>

                                        <span className="inline-flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
                                          <MapPin size={12} className="text-amber-500" />
                                          <span>{solutionDraft.target}</span>
                                        </span>
                                      </div>

                                      {/* Structured Implementation Instruction */}
                                      <div className="space-y-1.5">
                                        <p className="text-xs font-semibold text-foreground flex items-center gap-1.5">
                                          <Lightbulb size={14} className="text-amber-500" />
                                          {isDe ? "Empfohlene Umsetzung im CMS / Quellcode:" : "Recommended Implementation Guide:"}
                                        </p>
                                        <p className="text-xs text-muted-foreground leading-relaxed break-words pl-5">
                                          {solutionDraft.instruction}
                                        </p>
                                      </div>

                                      {/* IDE Code / Snippet Box with Window Header */}
                                      <div className="relative w-full min-w-0 max-w-full rounded-xl border border-zinc-800 bg-zinc-950 overflow-hidden shadow-inner">
                                        {/* Window Titlebar */}
                                        <div className="flex items-center justify-between border-b border-zinc-800/80 bg-zinc-900/90 px-4 py-2 text-xs">
                                          <div className="flex items-center gap-2">
                                            <div className="flex items-center gap-1.5">
                                              <span className="h-2.5 w-2.5 rounded-full bg-red-500/80" />
                                              <span className="h-2.5 w-2.5 rounded-full bg-amber-500/80" />
                                              <span className="h-2.5 w-2.5 rounded-full bg-emerald-500/80" />
                                            </div>
                                            <span className="ml-2 font-mono text-[11px] text-zinc-400">
                                              {solutionDraft.filename}
                                            </span>
                                          </div>

                                          <button
                                            type="button"
                                            onClick={() => handleCopy(rec.id, solutionDraft.snippet)}
                                            className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-700 bg-zinc-800/80 px-2.5 py-1 text-[11px] font-semibold text-zinc-200 hover:bg-zinc-700 hover:text-white transition cursor-pointer shadow-sm"
                                          >
                                            {copiedTaskId === rec.id ? (
                                              <>
                                                <Check size={12} className="text-emerald-400" />
                                                <span className="text-emerald-400 font-bold">
                                                  {isDe ? "Kopiert!" : "Copied!"}
                                                </span>
                                              </>
                                            ) : (
                                              <>
                                                <Copy size={12} />
                                                <span>{isDe ? "Code kopieren" : "Copy Snippet"}</span>
                                              </>
                                            )}
                                          </button>
                                        </div>

                                        {/* Monospace Syntax Box */}
                                        <div className="p-4 overflow-x-auto max-w-full">
                                          <pre className="whitespace-pre-wrap break-words font-mono text-[11px] leading-relaxed text-emerald-400 select-all max-w-full">
                                            {solutionDraft.snippet}
                                          </pre>
                                        </div>
                                      </div>
                                    </div>
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <p className="text-center py-4 text-xs text-muted-foreground">{t("no_recommendations")}</p>
                      )}
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        ) : (
          <div className="p-16 text-center space-y-3">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-muted text-muted-foreground">
              <CheckCircle2 size={24} />
            </div>
            <h3 className="text-base font-semibold text-foreground">{t("no_results")}</h3>
            <p className="max-w-md mx-auto text-xs text-muted-foreground">
              {summary.total_pages ? t("no_results") : t("no_pages")}
            </p>
          </div>
        )}
      </section>
    </div>
  );
}

// Helpers & Subcomponents

function KpiCard({
  icon: Icon,
  label,
  value,
  subtext,
  tone = "default",
}: {
  icon: typeof AlertTriangle;
  label: string;
  value: number;
  subtext: string;
  tone?: "default" | "success" | "warning" | "danger";
}) {
  return (
    <article
      className={cn(
        "rounded-2xl border bg-card p-5 shadow-sm space-y-2",
        tone === "danger" && "border-destructive/30",
        tone === "warning" && "border-amber-500/30",
        tone === "success" && "border-emerald-500/30",
      )}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-muted-foreground">{label}</span>
        <Icon
          size={18}
          className={
            tone === "danger"
              ? "text-destructive"
              : tone === "warning"
                ? "text-amber-500"
                : tone === "success"
                  ? "text-emerald-600"
                  : "text-primary"
          }
        />
      </div>
      <p className="text-3xl font-bold tracking-tight text-foreground">{value}</p>
      <p className="text-[11px] text-muted-foreground font-medium">{subtext}</p>
    </article>
  );
}

function TabButton({
  active,
  onClick,
  label,
  count,
  icon: Icon,
  highlight = false,
}: {
  active: boolean;
  onClick: () => void;
  label: string;
  count?: number;
  icon?: typeof Zap;
  highlight?: boolean;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold transition cursor-pointer",
        active
          ? "bg-primary text-primary-foreground shadow-sm"
          : "text-muted-foreground hover:bg-muted hover:text-foreground",
        highlight && !active && "text-red-600 dark:text-red-400 bg-red-500/10 hover:bg-red-500/20",
      )}
    >
      {Icon && <Icon size={13} className="fill-current" />}
      <span>{label}</span>
      {count !== undefined && (
        <span
          className={cn(
            "rounded-full px-2 py-0.5 text-[10px] font-bold",
            active
              ? "bg-primary-foreground/20 text-primary-foreground"
              : "bg-muted text-muted-foreground",
          )}
        >
          {count}
        </span>
      )}
    </button>
  );
}

function PageStatusIcon({ status }: { status: string }) {
  if (status === "completed") {
    return <CheckCircle2 className="text-emerald-600" size={20} />;
  }
  if (status === "analyzing") {
    return <LoaderCircle className="animate-spin text-primary" size={20} />;
  }
  if (status === "needs_attention") {
    return <AlertTriangle className="text-amber-500" size={20} />;
  }
  return <Code2 className="text-muted-foreground" size={20} />;
}

function CategoryBadge({ category, t }: { category: string; t: ReturnType<typeof useTranslations> }) {
  const label =
    category === "schema"
      ? t("category_schema")
      : category === "citations"
        ? t("category_citation")
        : category === "content"
          ? t("category_content")
          : t("category_structure");

  const style =
    category === "schema"
      ? "bg-purple-500/10 text-purple-700 dark:text-purple-300 border-purple-500/30"
      : category === "citations"
        ? "bg-blue-500/10 text-blue-700 dark:text-blue-300 border-blue-500/30"
        : category === "content"
          ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/30"
          : "bg-amber-500/10 text-amber-700 dark:text-amber-300 border-amber-500/30";

  return <span className={cn("rounded-full border px-2.5 py-0.5 text-[11px] font-semibold shrink-0", style)}>{label}</span>;
}

function PriorityPill({ priority, t }: { priority: RecommendationPriority; t: ReturnType<typeof useTranslations> }) {
  const style =
    priority === "high"
      ? "bg-red-500/10 text-red-700 dark:text-red-300 border-red-500/30"
      : priority === "medium"
        ? "bg-amber-500/10 text-amber-700 dark:text-amber-300 border-amber-500/30"
        : "bg-muted text-muted-foreground border-border";

  return (
    <span className={cn("rounded-full border px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider shrink-0", style)}>
      {t(priority)}
    </span>
  );
}

function EffortBadge({
  effort,
  locale,
}: {
  effort: { label: string; tone: "easy" | "moderate" | "hard" };
  locale: string;
}) {
  const isDe = locale === "de";
  const displayLabel =
    effort.tone === "easy"
      ? isDe
        ? "10-15 Min. (Quick Win)"
        : "10-15 Min (Quick Win)"
      : effort.tone === "moderate"
        ? isDe
          ? "1-2 Std. (Moderat)"
          : "1-2 Hours (Moderate)"
        : isDe
          ? "Umfassend (Inhalt)"
          : "In-Depth Refactor";

  const style =
    effort.tone === "easy"
      ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/30"
      : effort.tone === "moderate"
        ? "bg-sky-500/10 text-sky-700 dark:text-sky-300 border-sky-500/30"
        : "bg-orange-500/10 text-orange-700 dark:text-orange-300 border-orange-500/30";

  return (
    <span className={cn("inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-medium shrink-0", style)}>
      <Clock size={11} />
      <span>{displayLabel}</span>
    </span>
  );
}

function extractPath(url: string) {
  try {
    const parsed = new URL(url);
    return parsed.pathname === "/" ? parsed.hostname : parsed.pathname;
  } catch {
    return url;
  }
}

function inferPriority(desc: string, reason?: string | null): RecommendationPriority {
  const text = `${desc} ${reason || ""}`.toLowerCase();
  const highSignals = [
    "schema", "json-ld", "structured data", "deadline", "admission", "bewerbung",
    "frist", "voraussetzung", "h1", "contact", "missing", "unclear", "critical",
    "faq", "direct answer", "no clear answer",
  ];
  if (highSignals.some((k) => text.includes(k))) return "high";

  const lowSignals = [
    "minor", "styling", "spacing", "consider", "optional", "wording", "aesthetic",
    "typography", "secondary",
  ];
  if (lowSignals.some((k) => text.includes(k))) return "low";

  return "medium";
}

function isHighPriorityRecommendation(recommendation: RecommendationTask): boolean {
  return (
    recommendation.priority === "high" ||
    inferPriority(recommendation.description, recommendation.reason) === "high"
  );
}

function inferCategory(desc: string, reason?: string | null): "schema" | "citations" | "content" | "structure" {
  const text = `${desc} ${reason || ""}`.toLowerCase();
  if (text.includes("schema") || text.includes("json-ld") || text.includes("structured data") || text.includes("metadata")) {
    return "schema";
  }
  if (text.includes("citation") || text.includes("author") || text.includes("source") || text.includes("doi") || text.includes("reference")) {
    return "citations";
  }
  if (text.includes("heading") || text.includes("h1") || text.includes("h2") || text.includes("hierarchy") || text.includes("table of contents")) {
    return "structure";
  }
  return "content";
}

function inferEffort(category: string, desc: string): { label: string; tone: "easy" | "moderate" | "hard" } {
  const text = desc.toLowerCase();
  if (category === "schema" || text.includes("h1") || text.includes("meta") || text.includes("tag") || text.includes("title")) {
    return { label: "10-15 Min (Quick Win)", tone: "easy" };
  }
  if (category === "structure" || category === "citations" || text.includes("faq") || text.includes("author") || text.includes("link")) {
    return { label: "1-2 Hours (Moderate)", tone: "moderate" };
  }
  return { label: "In-Depth Refactor", tone: "hard" };
}

function generateSolutionSnippet(pageTitle: string, desc: string, category: string, isDe: boolean) {
  if (category === "schema") {
    return {
      type: "JSON-LD Schema",
      filename: "schema-program.json",
      target: isDe ? "HTML <head> / CMS Header-Code" : "HTML <head> / CMS Header Injection",
      instruction: isDe
        ? "Fügen Sie das folgende strukturierte JSON-LD Schema in den <head>-Bereich der Seite ein, damit KI-Suchmaschinen das Studienangebot direkt indizieren können:"
        : "Add the following structured JSON-LD schema into your HTML <head> so AI search engines (ChatGPT, Perplexity) immediately recognize and cite this degree program:",
      snippet: `<script type="application/ld+json">\n{\n  "@context": "https://schema.org",\n  "@type": "EducationalOccupationalProgram",\n  "name": "${pageTitle}",\n  "provider": {\n    "@type": "CollegeOrUniversity",\n    "name": "Technische Hochschule Würzburg-Schweinfurt",\n    "url": "https://www.thws.de"\n  }\n}\n</script>`,
    };
  }
  if (category === "citations") {
    return {
      type: "Markdown / HTML References",
      filename: "academic-citations.md",
      target: isDe ? "Hauptinhaltsbereich / Fußzeile" : "Main Body / Content Footer",
      instruction: isDe
        ? "Binden Sie autorisierte Ansprechpartner, Dozenten und DOI-Referenzen ein, um der KI verifizierbare Zitationsquellen bereitzustellen:"
        : "Incorporate direct faculty contacts, responsible lecturers, and DOI references to provide verifiable citation sources for LLMs:",
      snippet: isDe
        ? `### Akademische Quellen & Studiengangsleitung\n- **Fachverantwortung:** Prof. Dr. [Dozentenname], Fakultät Informatik und Wirtschaftsinformatik\n- **Offizieller Kontakt:** studienberatung@thws.de | Tel: +49 931 3511-0\n- **Modulhandbuch & Prüfungsordnung:** [Offizieller PDF- & DOI-Link]`
        : `### Academic References & Faculty Leadership\n- **Program Lead:** Prof. Dr. [Author Name], Department of Computer Science\n- **Official Inquiries:** advising@thws.de | Tel: +49 931 3511-0\n- **Accreditation & Curriculum Ref:** [Direct Module Catalog Link]`,
    };
  }
  if (category === "structure") {
    return {
      type: "Hierarchical Headings",
      filename: "h2-h3-structure.md",
      target: isDe ? "Inhaltsstruktur (H2/H3)" : "Content Layout (H2/H3)",
      instruction: isDe
        ? "Strukturieren Sie den Seiteninhalt mit klaren Frage-Antwort-Überschriften für direkte LLM-Zusammenfassungen:"
        : "Structure the page content using direct question-and-answer headings for immediate LLM information extraction:",
      snippet: isDe
        ? `## Was ist ${pageTitle} und an wen richtet sich das Angebot?\n[Hier eine prägnante 2-Satz-Zusammenfassung einfügen, die KIs direkt zitieren können.]\n\n## Bewerbungsfristen und Zulassungsvoraussetzungen\n- **Frist:** 15. Juli (Wintersemester) / 15. Januar (Sommersemester)\n- **Voraussetzung:** Hochschulzugangsberechtigung und Vorpraktikum`
        : `## What is ${pageTitle}?\n[Provide a concise 2-sentence direct answer for LLM direct extraction]\n\n## Admission & Application Deadlines\n- **Deadline:** July 15 (Winter Semester) / January 15 (Summer Semester)\n- **Key Requirements:** Relevant entrance qualification and preparatory internship`,
    };
  }
  return {
    type: "Content Depth",
    filename: "program-overview.md",
    target: isDe ? "Fließtext / Absätze" : "Main Paragraph Content",
    instruction: isDe
      ? "Erweitern Sie den fachlichen Fließtext, um die Entitäten und Kernkompetenzen für generative Suchmaschinen greifbarer zu machen:"
      : "Expand the main descriptive content to give generative search engines richer semantic entity connections:",
    snippet: isDe
      ? `## Studienprofil & Kompetenzfelder\n${pageTitle} vermittelt fundierte Kompetenzen in praxisorientierter Informatik, digitaler Transformation und angewandter Softwareentwicklung, kombiniert mit interdisziplinären Laborprojekten.`
      : `## Program Focus & Core Competencies\n${pageTitle} provides deep competencies in practical software engineering, digital transformation, and applied artificial intelligence through interdisciplinary lab modules.`,
  };
}
