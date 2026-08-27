"use client";

import Link from "next/link";
import { Suspense, useEffect, useRef, useState } from "react";
import { useParams, useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock3,
  FileText,
  Globe,
  Search,
  ShieldCheck,
  Sparkles,
  Star,
} from "lucide-react";
import { useTranslations } from "next-intl";

import { apiFetch } from "@/lib/auth";

type Project = {
  id: string;
  name: string;
  domain: string;
  website_url: string;
};

type ReportPage = {
  page_id: string;
  url: string;
  title: string | null;
  h1: string | null;
  status: string;
  last_crawled: string | null;
  score: number | null;
  stars: number | null;
  content_type: string | null;
  summary: string | null;
  gaps: string[];
  score_status: "completed" | "partial" | "pending" | "failed" | "not_available";
};

type ReportList = {
  project: Project;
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
  limit: number;
  offset: number;
  pages: ReportPage[];
};

type ReportDetail = ReportPage & {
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
  page_audit: PageAudit | null;
};

type PageAudit = {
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
};

const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
type ReportsTranslator = ReturnType<typeof useTranslations>;

export default function ReportCenterPage() {
  return (
    <Suspense fallback={null}>
      <ReportCenterContent />
    </Suspense>
  );
}

function ReportCenterContent() {
  const { locale } = useParams<{ locale: string }>();
  const query = useSearchParams();
  const tReports = useTranslations("reports_center");
  const [projects, setProjects] = useState<Project[]>([]);
  const [report, setReport] = useState<ReportList | null>(null);
  const [detail, setDetail] = useState<ReportDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isDetailLoading, setIsDetailLoading] = useState(false);
  const [detailFailed, setDetailFailed] = useState(false);
  const detailRef = useRef<HTMLDivElement | null>(null);
  const search = query.get("search") ?? "";
  const status = query.get("status") ?? "";
  const requestedProjectId = query.get("projectId");
  const requestedPageId = query.get("page");

  // The page list only depends on the project and the filters. Selecting a page must not
  // reload it, otherwise every click blanks the whole screen and looks like nothing happened.
  useEffect(() => {
    let active = true;
    async function loadReport() {
      setIsLoading(true);
      const loadedProjects = await fetchProjects();
      const selectedProjectId = requestedProjectId ?? loadedProjects[0]?.id;
      const loadedReport = selectedProjectId
        ? await fetchReport({ projectId: selectedProjectId, search, status })
        : null;

      if (active) {
        setProjects(loadedProjects);
        setReport(loadedReport);
        setIsLoading(false);
      }
    }
    void loadReport();
    return () => {
      active = false;
    };
  }, [requestedProjectId, search, status]);

  const projectId = report?.project.id;
  const selectedPageId = requestedPageId ?? report?.pages[0]?.page_id;

  useEffect(() => {
    if (!projectId || !selectedPageId) {
      setDetail(null);
      setDetailFailed(false);
      return;
    }

    let active = true;
    setIsDetailLoading(true);
    setDetailFailed(false);
    void fetchReportDetail(projectId, selectedPageId).then((loadedDetail) => {
      if (!active) {
        return;
      }
      setDetail(loadedDetail);
      setDetailFailed(loadedDetail === null);
      setIsDetailLoading(false);
    });
    return () => {
      active = false;
    };
  }, [projectId, selectedPageId]);

  // The detail card sits below a long list, so a selection made further down the page would
  // otherwise change nothing the reader can see.
  useEffect(() => {
    if (!requestedPageId || !detail) {
      return;
    }
    detailRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [requestedPageId, detail]);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Header title={tReports("title")} subtitle={tReports("subtitle")} badge={tReports("badge")} />
        <EmptyState title={tReports("title")} note={tReports("loading")} />
      </div>
    );
  }

  if (!projects.length || !report) {
    return (
      <div className="space-y-6">
        <Header title={tReports("title")} subtitle={tReports("subtitle")} badge={tReports("badge")} />
        <EmptyState title={tReports("no_data_title")} note={tReports("no_data_note")} />
      </div>
    );
  }

  const hrefBase = `/${locale ?? "tr"}/recommendations`;

  return (
    <div className="space-y-8">
      <Header title={tReports("title")} subtitle={tReports("subtitle")} badge={tReports("badge")} />

      <div className="flex flex-wrap gap-2">
        {projects.map((project) => (
          <Link
            key={project.id}
            href={`${hrefBase}?projectId=${project.id}`}
            className={`rounded-xl border px-4 py-2 text-sm font-medium transition-colors ${
              project.id === report.project.id
                ? "border-primary bg-primary text-primary-foreground"
                : "border-border bg-background text-foreground hover:bg-muted"
            }`}
          >
            {project.name}
          </Link>
        ))}
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        <MetricCard
          icon={<Globe size={18} />}
          label={tReports("total_pages")}
          value={report.status_counts.total.toLocaleString("tr-TR")}
          note={report.project.domain}
        />
        <MetricCard
          icon={<CheckCircle2 size={18} />}
          label={tReports("crawled_pages")}
          value={report.status_counts.done.toLocaleString("tr-TR")}
          note={tReports("crawl_ready_note")}
        />
        <MetricCard
          icon={<Sparkles size={18} />}
          label={tReports("scored_pages")}
          value={report.scored_pages.toLocaleString("tr-TR")}
          note={tReports("page_level_note")}
        />
        <MetricCard
          icon={<Star size={18} />}
          label={tReports("project_score")}
          value={formatScore(report.project_score)}
          note={
            report.aggregate_score === null
              ? tReports("score_waiting")
              : `${tReports("aggregate_score")}: ${formatScore(report.aggregate_score)}`
          }
        />
      </div>

      <div className="grid gap-6">
        <section className="rounded-3xl border border-border bg-background p-6">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <h2 className="text-xl font-semibold text-foreground">{tReports("page_list_title")}</h2>
              <p className="mt-1 text-sm text-muted-foreground">{tReports("page_list_subtitle")}</p>
            </div>
            <form className="flex flex-col gap-2 sm:flex-row" action={hrefBase}>
              <input type="hidden" name="projectId" value={report.project.id} />
              <label className="flex min-w-64 items-center gap-2 rounded-xl border border-border bg-card px-3 py-2 text-sm">
                <Search size={16} className="text-muted-foreground" />
                <input
                  name="search"
                  defaultValue={search}
                  placeholder={tReports("search_placeholder")}
                  className="w-full bg-transparent text-foreground outline-none placeholder:text-muted-foreground"
                />
              </label>
              <select
                name="status"
                defaultValue={status}
                className="rounded-xl border border-border bg-card px-3 py-2 text-sm text-foreground outline-none"
              >
                <option value="">{tReports("all_statuses")}</option>
                <option value="done">{tReports("status_done")}</option>
                <option value="pending">{tReports("status_pending")}</option>
                <option value="failed">{tReports("status_failed")}</option>
                <option value="processing">{tReports("status_processing")}</option>
              </select>
              <button className="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground">
                {tReports("apply_filters")}
              </button>
            </form>
          </div>

          <div className="mt-6 overflow-hidden rounded-2xl border border-border">
            <div className="grid grid-cols-[1.3fr_8rem_8rem_2.5rem] gap-4 bg-muted px-4 py-3 text-xs font-semibold uppercase text-muted-foreground">
              <span>{tReports("table_page")}</span>
              <span>{tReports("table_status")}</span>
              <span>{tReports("table_score")}</span>
              <span />
            </div>
            {report.pages.length === 0 ? (
              <div className="px-4 py-10 text-center text-sm text-muted-foreground">
                {tReports("no_matching_pages")}
              </div>
            ) : (
              <div className="divide-y divide-border">
                {report.pages.map((page) => (
                  <Link
                    key={page.page_id}
                    href={buildDetailHref({
                      hrefBase,
                      projectId: report.project.id,
                      pageId: page.page_id,
                      search,
                      status,
                    })}
                    className={`grid grid-cols-[1.3fr_8rem_8rem_2.5rem] gap-4 px-4 py-4 transition-colors hover:bg-muted/60 ${
                      detail?.page_id === page.page_id ? "bg-primary/5" : "bg-background"
                    }`}
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-foreground">
                        {page.title || page.h1 || tReports("untitled_page")}
                      </p>
                      <p className="mt-1 truncate text-xs text-muted-foreground">{page.url}</p>
                    </div>
                    <StatusBadge status={page.status} tReports={tReports} />
                    <ScoreBlock page={page} tReports={tReports} />
                    <span className="flex items-center justify-end text-muted-foreground">
                      <ArrowRight size={16} />
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </section>

        <div ref={detailRef} className="scroll-mt-6">
          {isDetailLoading ? (
            <EmptyState title={tReports("title")} note={tReports("detail_loading")} />
          ) : detail ? (
            <PageDetail detail={detail} tReports={tReports} />
          ) : detailFailed ? (
            <EmptyState
              title={tReports("detail_failed_title")}
              note={tReports("detail_failed_note")}
            />
          ) : (
            <EmptyState
              title={tReports("detail_empty_title")}
              note={tReports("detail_empty_note")}
            />
          )}
        </div>
      </div>
    </div>
  );
}

function Header({
  badge,
  title,
  subtitle,
}: {
  badge: string;
  title: string;
  subtitle: string;
}) {
  return (
    <div>
      <p className="text-sm font-medium text-primary">{badge}</p>
      <h1 className="mt-1 text-4xl font-bold tracking-tight text-foreground">{title}</h1>
      <p className="mt-2 max-w-3xl text-muted-foreground">{subtitle}</p>
    </div>
  );
}

function MetricCard({
  icon,
  label,
  value,
  note,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  note: string;
}) {
  return (
    <div className="rounded-3xl border border-border bg-background p-6">
      <div className="flex items-center gap-3 text-muted-foreground">
        {icon}
        <span className="text-sm">{label}</span>
      </div>
      <p className="mt-4 text-3xl font-bold text-foreground">{value}</p>
      <p className="mt-1 text-sm text-muted-foreground">{note}</p>
    </div>
  );
}

function StatusBadge({
  status,
  tReports,
}: {
  status: string;
  tReports: ReportsTranslator;
}) {
  const labelByStatus: Record<string, string> = {
    done: tReports("status_done"),
    pending: tReports("status_pending"),
    failed: tReports("status_failed"),
    processing: tReports("status_processing"),
  };

  return (
    <span className="inline-flex h-8 w-fit items-center rounded-full bg-muted px-3 text-xs font-medium text-foreground">
      {labelByStatus[status] ?? status}
    </span>
  );
}

function ScoreBlock({
  page,
  tReports,
}: {
  page: ReportPage;
  tReports: ReportsTranslator;
}) {
  if (page.score === null) {
    return (
      <div className="text-sm">
        <p className="font-medium text-muted-foreground">{tReports("score_waiting")}</p>
        <p className="mt-1 text-xs text-muted-foreground">
          {scoreStatusLabel(page.score_status, tReports)}
        </p>
      </div>
    );
  }

  return (
    <div>
      <p className="text-sm font-semibold text-foreground">{formatScore(page.score)}</p>
      <div className="mt-1 flex gap-0.5 text-primary">
        {Array.from({ length: 5 }).map((_, index) => (
          <Star
            key={index}
            size={13}
            fill={index + 1 <= Math.round(page.stars ?? 0) ? "currentColor" : "none"}
          />
        ))}
      </div>
      <p className="mt-1 text-xs text-muted-foreground">
        {scoreStatusLabel(page.score_status, tReports)}
      </p>
    </div>
  );
}

function PageDetail({
  detail,
  tReports,
}: {
  detail: ReportDetail;
  tReports: ReportsTranslator;
}) {
  const criteria = detail.criteria ?? [];
  const steps = detail.steps ?? [];
  const gaps = detail.gaps ?? [];
  const actions = detail.recommended_actions ?? [];
  const hasActions = actions.length > 0;

  return (
    <section className="rounded-3xl border border-border bg-background p-6 shadow-sm">
      <div className="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
        <div className="min-w-0">
          <p className="text-sm font-medium text-primary">{tReports("detail_badge")}</p>
          <h2 className="mt-1 text-3xl font-semibold tracking-tight text-foreground">
            {detail.title || detail.h1 || tReports("untitled_page")}
          </h2>
          <p className="mt-2 break-all text-sm text-muted-foreground">{detail.url}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Pill
            label={scoreStatusLabel(detail.score_status, tReports)}
            tone={detail.score_status === "failed" ? "danger" : "neutral"}
          />
          {detail.content_type ? <Pill label={detail.content_type} tone="neutral" /> : null}
        </div>
      </div>

      <div className="mt-6 grid gap-3 md:grid-cols-4">
        <MiniMetric label={tReports("table_score")} value={formatScore(detail.score)} />
        <MiniMetric label={tReports("content_type")} value={detail.content_type ?? "-"} />
        <MiniMetric label={tReports("provider")} value={detail.model ?? detail.provider ?? "-"} />
        <MiniMetric
          label={tReports("status_label")}
          value={scoreStatusLabel(detail.score_status, tReports)}
        />
      </div>

      <div className="mt-8 grid gap-6 xl:grid-cols-[1fr_1fr]">
        <section>
          <h3 className="flex items-center gap-2 text-lg font-semibold text-foreground">
            <FileText size={18} />
            {tReports("executive_summary")}
          </h3>
          <p className="mt-3 rounded-2xl border border-border bg-background p-5 text-sm leading-7 text-foreground shadow-sm">
            {detail.summary || tReports("summary_waiting")}
          </p>
        </section>

        <section>
          <h3 className="flex items-center gap-2 text-lg font-semibold text-foreground">
            <AlertTriangle size={18} />
            {tReports("gaps_title")}
          </h3>
          <div className="mt-3 space-y-2">
            {gaps.length ? (
              gaps.map((gap, index) => (
                <div
                  key={`${index}-${gap}`}
                  className="flex gap-3 rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm leading-6 text-rose-950 shadow-sm dark:border-rose-900/60 dark:bg-rose-950/25 dark:text-rose-100"
                >
                  <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-rose-600 text-xs font-semibold text-white">
                    {index + 1}
                  </span>
                  <span>{gap}</span>
                </div>
              ))
            ) : (
              <p className="rounded-2xl bg-muted p-4 text-sm text-muted-foreground">
                {tReports("gaps_waiting")}
              </p>
            )}
          </div>
        </section>
      </div>

      <section className="mt-8">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-foreground">
          <Sparkles size={18} />
          {tReports("criteria_breakdown")}
        </h3>
        <div className="mt-3 grid gap-3 lg:grid-cols-2 xl:grid-cols-3">
          {criteria.length ? (
            criteria.map((criterion) => (
              <div
                key={criterion.criterion_code ?? criterion.criterion_name}
                className="rounded-2xl border border-border p-4"
              >
                <div className="flex items-center justify-between gap-3">
                  <p className="text-sm font-semibold text-foreground">
                    {criterion.criterion_name ?? criterion.criterion_code}
                  </p>
                  <p className="text-sm font-semibold text-primary">
                    {formatScore(criterion.normalized_score)}
                  </p>
                </div>
                {criterion.summary ? (
                  <p className="mt-2 text-xs leading-5 text-muted-foreground">{criterion.summary}</p>
                ) : null}
              </div>
            ))
          ) : (
            <p className="rounded-2xl bg-muted p-4 text-sm text-muted-foreground">
              {tReports("criteria_waiting")}
            </p>
          )}
        </div>
      </section>

      <PageAuditSection audit={detail.page_audit} tReports={tReports} />

      <section className="mt-8">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-foreground">
          <FileText size={18} />
          {tReports("step_outputs")}
        </h3>
        <div className="mt-3">
          {steps.length ? (
            <ol className="space-y-3">
              {steps.map((step, index) => (
                <li
                  key={`${step.step_code}-${step.criterion_code ?? "detect"}-${index}`}
                  className="rounded-2xl border border-border bg-background p-4"
                >
                  <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
                    <div className="flex gap-3">
                      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary text-sm font-semibold text-primary-foreground">
                        {index + 1}
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-foreground">
                          {formatStepName(step.step_code)}
                        </p>
                        <p className="mt-1 text-xs text-muted-foreground">
                          {step.criterion_code ?? tReports("content_type_detection")}
                        </p>
                      </div>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <Pill
                        label={stepStateLabel(step.parse_status ?? step.status, tReports)}
                        tone={isStepStateHealthy(step.parse_status ?? step.status) ? "neutral" : "danger"}
                      />
                      <Pill
                        label={
                          step.score !== null
                            ? `${tReports("step_score_label")}: ${formatStepScore(step.score, step.score_max)}`
                            : tReports("step_no_score")
                        }
                        tone="neutral"
                      />
                    </div>
                  </div>
                  <div className="mt-4 grid gap-3 xl:grid-cols-2">
                    <div>
                      <p className="mb-2 text-xs font-semibold uppercase text-muted-foreground">
                        {tReports("rendered_prompt_label")}
                      </p>
                      <pre className="max-h-56 overflow-auto whitespace-pre-wrap rounded-xl bg-muted p-3 text-xs leading-5 text-muted-foreground">
                        {step.rendered_prompt || step.prompt_template}
                      </pre>
                    </div>
                    <div>
                      <p className="mb-2 text-xs font-semibold uppercase text-muted-foreground">
                        {tReports("raw_response_label")}
                      </p>
                      <pre className="max-h-56 overflow-auto whitespace-pre-wrap rounded-xl bg-muted p-3 text-xs leading-5 text-muted-foreground">
                        {step.raw_response || tReports("raw_empty")}
                      </pre>
                    </div>
                  </div>
                  <details className="mt-3 rounded-xl border border-border bg-muted/40 p-3">
                    <summary className="cursor-pointer text-xs font-semibold uppercase text-muted-foreground">
                      {tReports("parsed_output_label")}
                    </summary>
                    <pre className="mt-3 max-h-56 overflow-auto rounded-lg bg-background p-3 text-xs leading-5 text-muted-foreground">
                      {JSON.stringify(step.parsed_output, null, 2)}
                    </pre>
                  </details>
                </li>
              ))}
            </ol>
          ) : (
            <p className="rounded-2xl bg-muted p-4 text-sm text-muted-foreground">
              {tReports("steps_waiting")}
            </p>
          )}
        </div>
      </section>

      <div className="mt-8 grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <section>
        <h3 className="flex items-center gap-2 text-lg font-semibold text-foreground">
          <CheckCircle2 size={18} />
          {tReports("actions_title")}
        </h3>
        <ol className="mt-3 space-y-2">
          {hasActions ? (
            actions.map((action, index) => (
              <li
                key={`${index}-${action}`}
                className="flex gap-3 rounded-2xl border border-emerald-200 bg-emerald-50 p-4 text-sm leading-6 text-emerald-950 dark:border-emerald-900/50 dark:bg-emerald-950/20 dark:text-emerald-100"
              >
                <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-emerald-600 text-xs font-semibold text-white">
                  {index + 1}
                </span>
                <span>{stripActionPrefix(action)}</span>
              </li>
            ))
          ) : (
            <li className="rounded-2xl bg-muted p-4 text-sm text-muted-foreground">
              {tReports("actions_waiting")}
            </li>
          )}
        </ol>
        </section>

        <section>
        <h3 className="flex items-center gap-2 text-lg font-semibold text-foreground">
          <Clock3 size={18} />
          {tReports("page_excerpt")}
        </h3>
        <p className="mt-3 max-h-52 overflow-y-auto rounded-2xl border border-border p-4 text-sm leading-6 text-muted-foreground">
          {detail.content_preview || tReports("excerpt_empty")}
        </p>
        </section>
      </div>
    </section>
  );
}

// The rule-based audit answers a different question than the LLM scoring above: it reports
// machine-readable page properties, so every finding is a plain present / missing statement.
function PageAuditSection({
  audit,
  tReports,
}: {
  audit: PageAudit | null;
  tReports: ReportsTranslator;
}) {
  return (
    <section className="mt-8">
      <h3 className="flex items-center gap-2 text-lg font-semibold text-foreground">
        <ShieldCheck size={18} />
        {tReports("audit_title")}
      </h3>
      <p className="mt-1 text-sm text-muted-foreground">{tReports("audit_subtitle")}</p>

      {audit ? (
        <div className="mt-3 rounded-2xl border border-border p-4">
          <div className="flex flex-wrap gap-2">
            <Pill label={`${tReports("audit_valid")}: ${audit.valid_count}`} tone="success" />
            <Pill
              label={`${tReports("audit_missing")}: ${audit.missing_count}`}
              tone={audit.missing_count ? "danger" : "neutral"}
            />
            <Pill
              label={`${tReports("audit_not_applicable")}: ${audit.not_applicable_count}`}
              tone="neutral"
            />
            <Pill
              label={`${tReports("audit_language")}: ${formatAuditLanguage(audit)}`}
              tone="neutral"
            />
          </div>

          <ul className="mt-4 space-y-2">
            {audit.signals.map((signal) => (
              <li
                key={`${signal.signal_key}-${signal.instance_key}`}
                className="flex flex-col gap-2 rounded-xl bg-muted/40 p-3 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="min-w-0">
                  <p className="text-sm font-medium text-foreground">
                    {signalLabel(signal.signal_key, tReports)}
                    {signal.instance_key !== "default" ? ` (${signal.instance_key})` : ""}
                  </p>
                  {signalNote(signal) ? (
                    <p className="mt-1 break-all text-xs text-muted-foreground">
                      {signalNote(signal)}
                    </p>
                  ) : null}
                </div>
                <Pill
                  label={signalStatusLabel(signal.status, tReports)}
                  tone={signalStatusTone(signal.status)}
                />
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <p className="mt-3 rounded-2xl bg-muted p-4 text-sm text-muted-foreground">
          {tReports("audit_waiting")}
        </p>
      )}
    </section>
  );
}

function signalLabel(signalKey: string, tReports: ReportsTranslator) {
  const labels: Record<string, string> = {
    "language.metadata": tReports("audit_signal_language_metadata"),
    "language.hreflang": tReports("audit_signal_hreflang"),
    "language.en_parity": tReports("audit_signal_en_parity"),
    "structured_data.formats": tReports("audit_signal_structured_data"),
    "structured_data.json_ld_parse": tReports("audit_signal_json_ld"),
    "schema.course": tReports("audit_signal_schema_course"),
    "schema.faq_page": tReports("audit_signal_schema_faq"),
    "schema.educational_occupational_program": tReports("audit_signal_schema_program"),
  };

  return labels[signalKey] ?? signalKey;
}

function signalStatusLabel(status: string, tReports: ReportsTranslator) {
  const labels: Record<string, string> = {
    valid: tReports("audit_status_valid"),
    missing: tReports("audit_status_missing"),
    not_applicable: tReports("audit_status_not_applicable"),
  };

  return labels[status] ?? status;
}

function signalStatusTone(status: string): "neutral" | "danger" | "success" {
  if (status === "valid") return "success";
  if (status === "missing") return "danger";
  return "neutral";
}

function signalNote(signal: PageAudit["signals"][number]) {
  const reason = typeof signal.details?.reason === "string" ? signal.details.reason : null;
  return signal.evidence_excerpt ?? reason;
}

function formatAuditLanguage(audit: PageAudit) {
  const declared = audit.declared_language ?? "-";
  const detected = audit.detected_language ?? "?";
  return declared === detected ? declared : `${declared} / ${detected}`;
}

function Pill({ label, tone }: { label: string; tone: "neutral" | "danger" | "success" }) {
  const toneClasses = {
    danger: "bg-rose-100 text-rose-700 dark:bg-rose-950/40 dark:text-rose-200",
    success: "bg-emerald-100 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-200",
    neutral: "bg-muted text-foreground",
  };

  return (
    <span
      className={`inline-flex h-8 items-center rounded-full px-3 text-xs font-semibold ${toneClasses[tone]}`}
    >
      {label}
    </span>
  );
}

function stripActionPrefix(value: string) {
  return value.replace(/^\s*İçeriği güçlendir:\s*/u, "").trim();
}

function formatStepName(stepCode: string) {
  return stepCode
    .replace(/([a-z])([A-Z])/g, "$1 $2")
    .replace(/_/g, " ")
    .replace(/^./, (character) => character.toUpperCase());
}

const healthyStepStates = new Set(["parsed", "completed", "running", "pending"]);

// `parse_status` only says whether the raw LLM answer could be read, never how the step
// scored. Extraction steps legitimately have no score, so both facts get their own pill.
function stepStateLabel(state: string, tReports: ReportsTranslator) {
  const labels: Record<string, string> = {
    parsed: tReports("step_state_parsed"),
    parse_failed: tReports("step_state_parse_failed"),
    failed: tReports("step_state_failed"),
    unsupported_parser: tReports("step_state_unsupported_parser"),
    not_configured: tReports("step_state_not_configured"),
    completed: tReports("step_state_completed"),
    running: tReports("step_state_running"),
    pending: tReports("step_state_pending"),
  };

  return labels[state] ?? state;
}

function isStepStateHealthy(state: string) {
  return healthyStepStates.has(state);
}

function formatStepScore(score: number, scoreMax: number | null) {
  if (scoreMax === null) {
    return formatScore(score);
  }

  return `${score}/${scoreMax}`;
}

function scoreStatusLabel(
  status: ReportPage["score_status"],
  tReports: ReportsTranslator,
) {
  const labels: Record<ReportPage["score_status"], string> = {
    completed: tReports("score_status_completed"),
    partial: tReports("score_status_partial"),
    pending: tReports("score_status_pending"),
    failed: tReports("score_status_failed"),
    not_available: tReports("score_status_not_available"),
  };

  return labels[status];
}

function MiniMetric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl bg-muted p-4">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="mt-1 truncate text-sm font-semibold text-foreground">{value}</p>
    </div>
  );
}

function EmptyState({ title, note }: { title: string; note: string }) {
  return (
    <div className="rounded-3xl border border-border bg-background p-8 text-center">
      <p className="text-lg font-semibold text-foreground">{title}</p>
      <p className="mt-2 text-sm text-muted-foreground">{note}</p>
    </div>
  );
}

async function fetchProjects(): Promise<Project[]> {
  try {
    const response = await apiFetch(`${apiBaseUrl}/projects/`, { cache: "no-store" });
    if (!response.ok) {
      return [];
    }

    return response.json();
  } catch {
    return [];
  }
}

async function fetchReport({
  projectId,
  search,
  status,
}: {
  projectId: string;
  search: string;
  status: string;
}): Promise<ReportList | null> {
  const url = new URL(`${apiBaseUrl}/reports/projects/${projectId}/pages`);
  url.searchParams.set("limit", "50");
  if (search) {
    url.searchParams.set("search", search);
  }
  if (status) {
    url.searchParams.set("status", status);
  }

  try {
    const response = await apiFetch(url, { cache: "no-store" });
    if (!response.ok) {
      return null;
    }

    return response.json();
  } catch {
    return null;
  }
}

async function fetchReportDetail(projectId: string, pageId: string): Promise<ReportDetail | null> {
  try {
    const response = await apiFetch(
      `${apiBaseUrl}/reports/projects/${projectId}/pages/${pageId}`,
      { cache: "no-store" }
    );
    if (!response.ok) {
      return null;
    }

    return response.json();
  } catch {
    return null;
  }
}

function formatScore(score: number | null): string {
  if (score === null) {
    return "-";
  }

  return `${Math.round(score)}/100`;
}

function buildDetailHref({
  hrefBase,
  projectId,
  pageId,
  search,
  status,
}: {
  hrefBase: string;
  projectId: string;
  pageId: string;
  search: string;
  status: string;
}) {
  const params = new URLSearchParams({ projectId, page: pageId });
  if (search) {
    params.set("search", search);
  }
  if (status) {
    params.set("status", status);
  }

  return `${hrefBase}?${params.toString()}`;
}
