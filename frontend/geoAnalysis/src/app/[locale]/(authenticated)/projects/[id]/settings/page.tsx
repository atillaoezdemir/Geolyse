"use client";

import { FormEvent, useEffect, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  Compass,
  Globe,
  HelpCircle,
  Save,
  Sliders,
  Trash2,
} from "lucide-react";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { deleteProject, updateProject, updateProjectCrawlConfig } from "@/api/projects";
import type { ProjectStatus } from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { useProjectAnalysis } from "@/hooks/use-project-data";
import { cn } from "@/lib/utils";

const STATUS_OPTIONS: Array<{
  value: ProjectStatus;
  labelKey: "status_active" | "status_inactive" | "status_archived";
  dotColor: string;
  activeClasses: string;
}> = [
  {
    value: "active",
    labelKey: "status_active",
    dotColor: "bg-emerald-500 ring-2 ring-emerald-500/30",
    activeClasses:
      "bg-emerald-50 text-emerald-900 border-emerald-300 shadow-xs dark:bg-emerald-950/50 dark:text-emerald-200 dark:border-emerald-700/60",
  },
  {
    value: "inactive",
    labelKey: "status_inactive",
    dotColor: "bg-slate-500 dark:bg-slate-400",
    activeClasses:
      "bg-white text-slate-900 border-slate-300 shadow-xs dark:bg-zinc-800 dark:text-zinc-100 dark:border-zinc-600",
  },
  {
    value: "archived",
    labelKey: "status_archived",
    dotColor: "bg-amber-500 ring-2 ring-amber-500/30",
    activeClasses:
      "bg-amber-50 text-amber-900 border-amber-300 shadow-xs dark:bg-amber-950/50 dark:text-amber-200 dark:border-amber-700/60",
  },
];

export default function ProjectSettingsPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const router = useRouter();
  const t = useTranslations("project_settings");
  const analysis = useProjectAnalysis(id);

  const [identity, setIdentity] = useState({
    name: "",
    website_url: "",
    sitemap_url: "",
    status: "active" as ProjectStatus,
  });

  const [crawl, setCrawl] = useState({
    allowed_hosts: "",
    include_path_prefixes: "/",
    exclude_path_prefixes: "",
    max_urls: 200,
    max_depth: 4,
    max_pdfs: 10,
    max_pdfs_per_page: 3,
    worker_limit: 20,
    ai_limit: 20,
    request_timeout: 10,
    retry_count: 2,
    concurrency_limit: 5,
  });

  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [feedback, setFeedback] = useState<{ type: "success" | "error"; text: string } | null>(
    null,
  );

  useEffect(() => {
    if (!analysis.data) return;
    const project = analysis.data.project;
    setIdentity({
      name: project.name || "",
      website_url: project.website_url || "",
      sitemap_url: project.sitemap_url || "",
      status: project.status || "active",
    });
    setCrawl({
      allowed_hosts: (project.allowed_hosts || []).join(", "),
      include_path_prefixes: (project.include_path_prefixes || ["/"]).join(", "),
      exclude_path_prefixes: (project.exclude_path_prefixes || []).join(", "),
      max_urls: project.max_urls ?? 200,
      max_depth: project.max_depth ?? 4,
      max_pdfs: project.max_pdfs ?? 10,
      max_pdfs_per_page: project.max_pdfs_per_page ?? 3,
      worker_limit: project.worker_limit ?? 20,
      ai_limit: project.ai_limit ?? 20,
      request_timeout: project.request_timeout ?? 10,
      retry_count: project.retry_count ?? 2,
      concurrency_limit: project.concurrency_limit ?? 5,
    });
  }, [analysis.data]);

  const list = (value: string) =>
    value
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean);

  const updateCrawl = <K extends keyof typeof crawl>(key: K, value: (typeof crawl)[K]) =>
    setCrawl((current) => ({ ...current, [key]: value }));

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setFeedback(null);
    try {
      await updateProject(id, {
        name: identity.name.trim(),
        website_url: identity.website_url.trim(),
        sitemap_url: identity.sitemap_url.trim() || undefined,
        status: identity.status,
      });
      await updateProjectCrawlConfig(id, {
        allowed_hosts: list(crawl.allowed_hosts),
        include_path_prefixes: list(crawl.include_path_prefixes),
        exclude_path_prefixes: list(crawl.exclude_path_prefixes),
        max_urls: crawl.max_urls,
        max_depth: crawl.max_depth,
        max_pdfs: crawl.max_pdfs,
        max_pdfs_per_page: crawl.max_pdfs_per_page,
        worker_limit: crawl.worker_limit,
        ai_limit: crawl.ai_limit,
        respect_robots_txt: true,
        request_timeout: crawl.request_timeout,
        retry_count: crawl.retry_count,
        concurrency_limit: crawl.concurrency_limit,
      });
      setFeedback({ type: "success", text: t("saved_success") });
      analysis.reload();
    } catch (reason) {
      setFeedback({
        type: "error",
        text: reason instanceof Error ? reason.message : t("saved_error"),
      });
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    setDeleting(true);
    try {
      await deleteProject(id);
      router.push(`/${locale}/projects`);
    } catch (reason) {
      setFeedback({
        type: "error",
        text: reason instanceof Error ? reason.message : "Failed to delete project.",
      });
      setConfirmDelete(false);
    } finally {
      setDeleting(false);
    }
  }

  if (analysis.isLoading || analysis.error || !analysis.data) {
    return (
      <ResourceState
        loading={analysis.isLoading}
        error={analysis.error}
        onRetry={analysis.reload}
      />
    );
  }

  return (
    <>
      <form className="w-full space-y-6 md:space-y-8" onSubmit={(event) => void submit(event)}>
        {/* Header with Save Button, Delete Button & Status */}
        <header className="flex flex-wrap items-center justify-between gap-4 rounded-3xl border bg-card p-6 shadow-sm md:p-8">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-primary">
              {t("admin_badge")}
            </p>
            <h1 className="mt-1 text-2xl font-bold tracking-tight md:text-3xl">{t("title")}</h1>
            <p className="mt-1.5 text-sm text-muted-foreground">{t("subtitle")}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            {feedback && (
              <div
                className={`flex items-center gap-2 rounded-xl border px-3.5 py-2 text-xs font-medium ${
                  feedback.type === "success"
                    ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                    : "border-destructive/30 bg-destructive/10 text-destructive"
                }`}
              >
                {feedback.type === "success" ? (
                  <CheckCircle2 size={15} />
                ) : (
                  <AlertCircle size={15} />
                )}
                <span>{feedback.text}</span>
              </div>
            )}
            <button
              type="button"
              onClick={() => setConfirmDelete(true)}
              className="inline-flex items-center gap-2 rounded-xl border border-destructive/30 bg-destructive/5 px-4 py-2.5 text-sm font-medium text-destructive transition hover:bg-destructive/15 cursor-pointer"
            >
              <Trash2 size={15} />
              {t("delete_project")}
            </button>
            <button
              type="submit"
              disabled={saving}
              className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-sm transition hover:opacity-90 disabled:opacity-50 cursor-pointer"
            >
              <Save size={16} />
              {saving ? t("saving") : t("save_changes")}
            </button>
          </div>
        </header>

      {/* Main Grid: Identity & Crawl Scope */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Panel 1: Identity */}
        <Panel
          icon={<Globe className="text-primary" size={20} />}
          title={t("identity_title")}
        >
          <div className="grid gap-4">
            <Field
              label={t("name_label")}
              required
              tooltip={t("name_tooltip")}
            >
              <input
                required
                className="w-full rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm transition focus-visible:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20"
                placeholder="e.g. University Faculty of Science"
                value={identity.name}
                onChange={(event) => setIdentity({ ...identity, name: event.target.value })}
              />
            </Field>

            <Field
              label={t("status_label")}
              required
              tooltip={t("status_tooltip")}
            >
              <div className="grid grid-cols-3 gap-1.5 rounded-2xl border border-input/60 bg-muted/60 p-1.5">
                {STATUS_OPTIONS.map((option) => {
                  const isSelected = identity.status === option.value;
                  return (
                    <button
                      key={option.value}
                      type="button"
                      onClick={() => setIdentity({ ...identity, status: option.value })}
                      className={cn(
                        "flex items-center justify-center gap-2 rounded-xl py-2.5 px-3 text-xs font-medium transition-all cursor-pointer border border-transparent",
                        isSelected
                          ? cn("border shadow-sm", option.activeClasses)
                          : "text-muted-foreground hover:bg-card/70 hover:text-foreground"
                      )}
                    >
                      <span
                        className={cn(
                          "size-2 rounded-full transition-transform",
                          option.dotColor,
                          isSelected && "scale-110"
                        )}
                      />
                      <span>{t(option.labelKey)}</span>
                    </button>
                  );
                })}
              </div>
            </Field>

            <Field
              label={t("website_url_label")}
              required
              tooltip={t("website_url_tooltip")}
            >
              <input
                required
                type="url"
                className="w-full rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm transition focus-visible:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20"
                placeholder="https://example.edu"
                value={identity.website_url}
                onChange={(event) =>
                  setIdentity({ ...identity, website_url: event.target.value })
                }
              />
            </Field>

            <Field
              label={t("sitemap_url_label")}
              tooltip={t("sitemap_url_tooltip")}
            >
              <input
                type="url"
                className="w-full rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm transition focus-visible:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20"
                placeholder="https://example.edu/sitemap.xml (optional)"
                value={identity.sitemap_url}
                onChange={(event) =>
                  setIdentity({ ...identity, sitemap_url: event.target.value })
                }
              />
            </Field>
          </div>
        </Panel>

        {/* Panel 2: Crawl Scope */}
        <Panel
          icon={<Compass className="text-primary" size={20} />}
          title={t("scope_title")}
        >
          <div className="grid gap-4">
            <Field
              label={t("allowed_hosts_label")}
              tooltip={t("allowed_hosts_tooltip")}
            >
              <input
                className="w-full rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm transition focus-visible:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20"
                placeholder="e.g. example.edu, blog.example.edu"
                value={crawl.allowed_hosts}
                onChange={(event) => updateCrawl("allowed_hosts", event.target.value)}
              />
            </Field>

            <Field
              label={t("included_paths_label")}
              tooltip={t("included_paths_tooltip")}
            >
              <input
                className="w-full rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm transition focus-visible:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20"
                placeholder="e.g. /, /departments, /news"
                value={crawl.include_path_prefixes}
                onChange={(event) => updateCrawl("include_path_prefixes", event.target.value)}
              />
            </Field>

            <Field
              label={t("excluded_paths_label")}
              tooltip={t("excluded_paths_tooltip")}
            >
              <input
                className="w-full rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm transition focus-visible:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20"
                placeholder="e.g. /admin, /login, /cart, /search"
                value={crawl.exclude_path_prefixes}
                onChange={(event) => updateCrawl("exclude_path_prefixes", event.target.value)}
              />
            </Field>
          </div>
        </Panel>
      </div>

      {/* Panel 3: Resource Limits */}
      <Panel
        icon={<Sliders className="text-primary" size={20} />}
        title={t("limits_title")}
      >
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          <NumericField
            label={t("max_urls_label")}
            value={crawl.max_urls}
            min={1}
            tooltip={t("max_urls_tooltip")}
            onChange={(value) => updateCrawl("max_urls", value)}
          />
          <NumericField
            label={t("max_depth_label")}
            value={crawl.max_depth}
            min={0}
            tooltip={t("max_depth_tooltip")}
            onChange={(value) => updateCrawl("max_depth", value)}
          />
          <NumericField
            label={t("max_pdfs_label")}
            value={crawl.max_pdfs}
            min={0}
            tooltip={t("max_pdfs_tooltip")}
            onChange={(value) => updateCrawl("max_pdfs", value)}
          />
          <NumericField
            label={t("max_pdfs_per_page_label")}
            value={crawl.max_pdfs_per_page}
            min={0}
            tooltip={t("max_pdfs_per_page_tooltip")}
            onChange={(value) => updateCrawl("max_pdfs_per_page", value)}
          />
          <NumericField
            label={t("worker_limit_label")}
            value={crawl.worker_limit}
            min={1}
            tooltip={t("worker_limit_tooltip")}
            onChange={(value) => updateCrawl("worker_limit", value)}
          />
          <NumericField
            label={t("ai_limit_label")}
            value={crawl.ai_limit}
            min={1}
            tooltip={t("ai_limit_tooltip")}
            onChange={(value) => updateCrawl("ai_limit", value)}
          />
          <NumericField
            label={t("timeout_label")}
            value={crawl.request_timeout}
            min={1}
            tooltip={t("timeout_tooltip")}
            onChange={(value) => updateCrawl("request_timeout", value)}
          />
          <NumericField
            label={t("retries_label")}
            value={crawl.retry_count}
            min={0}
            tooltip={t("retries_tooltip")}
            onChange={(value) => updateCrawl("retry_count", value)}
          />
          <NumericField
            label={t("concurrency_label")}
            value={crawl.concurrency_limit}
            min={1}
            tooltip={t("concurrency_tooltip")}
            onChange={(value) => updateCrawl("concurrency_limit", value)}
          />
        </div>
      </Panel>
    </form>

    {/* Delete Confirmation Popup Modal */}
    {confirmDelete && (
      <div
        role="dialog"
        aria-modal="true"
        className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 p-4 backdrop-blur-sm animate-in fade-in duration-150"
      >
        <div className="w-full max-w-md rounded-3xl border border-border bg-card p-6 shadow-2xl space-y-4">
          <div className="flex size-11 items-center justify-center rounded-2xl bg-destructive/10 text-destructive">
            <Trash2 size={22} />
          </div>
          <div>
            <h3 className="text-lg font-bold tracking-tight text-foreground">
              {t("delete_confirm_title")}
            </h3>
            <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
              {t("delete_confirm_desc")}
            </p>
          </div>
          <div className="flex items-center justify-end gap-3 pt-2">
            <button
              type="button"
              disabled={deleting}
              onClick={() => setConfirmDelete(false)}
              className="rounded-xl border border-border bg-background px-4 py-2.5 text-xs font-semibold text-foreground transition hover:bg-muted cursor-pointer disabled:opacity-50"
            >
              {t("delete_cancel_button")}
            </button>
            <button
              type="button"
              disabled={deleting}
              onClick={() => void handleDelete()}
              className="inline-flex items-center gap-2 rounded-xl bg-destructive px-4 py-2.5 text-xs font-semibold text-destructive-foreground transition hover:bg-destructive/90 cursor-pointer disabled:opacity-50"
            >
              <Trash2 size={14} />
              {deleting ? t("deleting") : t("delete_confirm_button")}
            </button>
          </div>
        </div>
      </div>
    )}
  </>
  );
}

function Panel({
  icon,
  title,
  className,
  children,
}: {
  icon: React.ReactNode;
  title: string;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <section className={cn("flex flex-col rounded-3xl border bg-card p-6 shadow-sm md:p-8", className)}>
      <div className="mb-5 flex items-center gap-3">
        <div className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-primary/10">
          {icon}
        </div>
        <h2 className="text-lg font-semibold tracking-tight">{title}</h2>
      </div>
      {children}
    </section>
  );
}

function Field({
  label,
  required,
  tooltip,
  children,
}: {
  label: string;
  required?: boolean;
  tooltip: string;
  children: React.ReactNode;
}) {
  return (
    <div className="group/field relative grid gap-1.5">
      <div className="flex items-center justify-between gap-2">
        <label className="flex items-center gap-1.5 text-xs font-semibold text-foreground/90">
          <span>{label}</span>
          {required && <span className="text-destructive font-normal">*</span>}
        </label>
        <div className="group relative inline-flex items-center">
          <HelpCircle
            className="size-3.5 text-muted-foreground/60 transition-colors hover:text-primary cursor-help"
            aria-label={tooltip}
          />
          {/* Tooltip on hover */}
          <div className="pointer-events-none absolute right-0 top-full z-50 mt-1.5 hidden w-64 rounded-xl border border-border bg-popover p-2.5 text-xs font-normal leading-relaxed text-popover-foreground shadow-xl group-hover:block animate-in fade-in zoom-in-95 duration-150">
            {tooltip}
          </div>
        </div>
      </div>
      {children}
    </div>
  );
}

function NumericField({
  label,
  value,
  min,
  tooltip,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  tooltip: string;
  onChange: (value: number) => void;
}) {
  return (
    <Field label={label} tooltip={tooltip}>
      <input
        min={min}
        type="number"
        className="w-full rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm transition focus-visible:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20"
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
      />
    </Field>
  );
}

