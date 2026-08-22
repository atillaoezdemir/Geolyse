"use client";

import { useCallback, useEffect, useState } from "react";
import { ArrowRight, Bot, Globe2, Play } from "lucide-react";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { apiFetch } from "@/lib/auth";

const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type Project = {
  id: string;
  name: string;
  domain: string;
};

type PipelineRun = {
  id: string;
  status: "QUEUED" | "RUNNING" | "SUCCEEDED" | "FAILED" | "CANCELLED";
  current_stage: string | null;
  error_message: string | null;
  urls_discovered: number;
  urls_processed: number;
  pdfs_discovered: number;
  pdfs_parsed: number;
  pages_sent_to_llm: number;
  error_count: number;
};

type ActiveRun = {
  id: string;
  projectId: string;
  source: "fetch" | "evaluation";
};

export default function SiteFetchPage() {
  const t = useTranslations("ai_pipeline_admin");
  const router = useRouter();
  const params = useParams<{ locale: string }>();
  const locale = params.locale ?? "tr";

  const [siteUrl, setSiteUrl] = useState("");
  const [sitemapUrl, setSitemapUrl] = useState("");
  const [fetchRunAi, setFetchRunAi] = useState(false);
  const [singlePageOnly, setSinglePageOnly] = useState(false);
  const [discoveryLimit, setDiscoveryLimit] = useState(20);
  const [workerLimit, setWorkerLimit] = useState(10);
  const [aiLimit, setAiLimit] = useState(5);
  const [fetchState, setFetchState] = useState<string>("");
  const [isFetching, setIsFetching] = useState(false);
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [runState, setRunState] = useState<string>("");
  const [isRunning, setIsRunning] = useState(false);
  const [activeRun, setActiveRun] = useState<ActiveRun | null>(null);

  const loadProjects = useCallback(async () => {
    try {
      const response = await apiFetch(`${apiBaseUrl}/projects/`, { cache: "no-store" });
      if (!response.ok) {
        return;
      }
      const data: Project[] = await response.json();
      setProjects(data);
      setSelectedProjectId((current) => current || data[0]?.id || "");
    } catch {
      setProjects([]);
    }
  }, []);

  useEffect(() => {
    void loadProjects();
  }, [loadProjects]);

  useEffect(() => {
    if (!activeRun) {
      return;
    }
    const runContext = activeRun;

    let cancelled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;

    async function pollRun() {
      try {
        const response = await apiFetch(`${apiBaseUrl}/pipeline-runs/${runContext.id}`, {
          cache: "no-store",
        });
        const run: PipelineRun = await response.json();
        if (!response.ok) {
          throw new Error((run as unknown as { detail?: string }).detail ?? `HTTP ${response.status}`);
        }
        if (cancelled) {
          return;
        }

        const progress = [
          run.current_stage ?? run.status,
          `${run.urls_processed}/${run.urls_discovered} URL`,
          `${run.pdfs_parsed}/${run.pdfs_discovered} PDF`,
          `${run.pages_sent_to_llm} LLM`,
        ].join(" · ");
        if (runContext.source === "fetch") {
          setFetchState(progress);
        } else {
          setRunState(progress);
        }

        if (run.status === "SUCCEEDED") {
          await loadProjects();
          router.push(`/${locale}/recommendations?projectId=${runContext.projectId}`);
          return;
        }
        if (run.status === "FAILED" || run.status === "CANCELLED") {
          const message = run.error_message ?? `Pipeline ${run.status.toLowerCase()}`;
          if (runContext.source === "fetch") {
            setFetchState(message);
            setIsFetching(false);
          } else {
            setRunState(message);
            setIsRunning(false);
          }
          setActiveRun(null);
          return;
        }
        timer = setTimeout(() => void pollRun(), 2000);
      } catch (pollError) {
        if (!cancelled) {
          const message = pollError instanceof Error ? pollError.message : "Pipeline status error";
          if (runContext.source === "fetch") {
            setFetchState(message);
            setIsFetching(false);
          } else {
            setRunState(message);
            setIsRunning(false);
          }
          setActiveRun(null);
        }
      }
    }

    void pollRun();
    return () => {
      cancelled = true;
      if (timer) {
        clearTimeout(timer);
      }
    };
  }, [activeRun, loadProjects, locale, router]);

  async function fetchSite() {
    if (!siteUrl.trim() || isFetching) {
      return;
    }

    setIsFetching(true);
    setFetchState(t("fetch_running"));
    try {
      const response = await apiFetch(`${apiBaseUrl}/admin/ai-pipeline/sites/fetch`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          website_url: sanitizeSiteUrl(siteUrl),
          sitemap_url: sitemapUrl || null,
          discovery_limit: singlePageOnly ? 1 : discoveryLimit,
          worker_limit: singlePageOnly ? 1 : workerLimit,
          run_ai: fetchRunAi,
          ai_limit: singlePageOnly ? 1 : aiLimit,
        }),
      });
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail ?? `HTTP ${response.status}`);
      }

      if (!payload.pipeline_run_id) {
        throw new Error("Pipeline run ID is missing");
      }
      setFetchState(`${payload.status ?? "QUEUED"} · ${payload.domain}`);
      setActiveRun({
        id: payload.pipeline_run_id,
        projectId: payload.project_id,
        source: "fetch",
      });
    } catch (fetchError) {
      setFetchState(fetchError instanceof Error ? fetchError.message : t("fetch_error"));
      setIsFetching(false);
    }
  }

  async function runEvaluation() {
    if (!selectedProjectId || isRunning) {
      return;
    }

    setIsRunning(true);
    setRunState(t("running"));
    try {
      const response = await apiFetch(
        `${apiBaseUrl}/admin/ai-pipeline/projects/${selectedProjectId}/runs`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ limit: 5, force: false }),
        }
      );
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail ?? `HTTP ${response.status}`);
      }
      if (!payload.pipeline_run_id) {
        throw new Error("Pipeline run ID is missing");
      }
      setRunState(payload.status ?? "QUEUED");
      setActiveRun({
        id: payload.pipeline_run_id,
        projectId: selectedProjectId,
        source: "evaluation",
      });
    } catch (runError) {
      setRunState(runError instanceof Error ? runError.message : t("run_error"));
      setIsRunning(false);
    }
  }

  return (
    <div className="space-y-8">
      <div>
        <p className="text-sm font-medium text-primary">{t("fetch_page_badge")}</p>
        <h1 className="mt-1 text-4xl font-bold tracking-tight text-foreground">
          {t("fetch_page_title")}
        </h1>
        <p className="mt-2 max-w-3xl text-muted-foreground">{t("fetch_page_subtitle")}</p>
      </div>

      <section className="overflow-hidden rounded-3xl border border-border bg-background shadow-sm">
        <div className="border-b border-border bg-muted/35 p-6">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
            <div>
              <h2 className="flex items-center gap-2 text-xl font-semibold text-foreground">
                <Globe2 size={20} />
                {t("fetch_site_title")}
              </h2>
              <p className="mt-1 text-sm text-muted-foreground">{t("fetch_site_note")}</p>
            </div>
            <button
              type="button"
              disabled={!siteUrl.trim() || isFetching}
              onClick={fetchSite}
              className="inline-flex w-fit items-center gap-2 rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isFetching ? <ArrowRight size={16} /> : <Play size={16} />}
              {isFetching ? t("fetch_running_short") : t("fetch_site")}
            </button>
          </div>
        </div>

        <div className="space-y-4 p-6">
          <div className="grid gap-3 lg:grid-cols-[1fr_1fr_auto]">
            <input
              value={siteUrl}
              onChange={(event) => setSiteUrl(event.target.value)}
              placeholder={t("site_url_placeholder")}
              className="rounded-xl border border-border bg-card px-3 py-3 text-sm outline-none"
            />
            <input
              value={sitemapUrl}
              onChange={(event) => setSitemapUrl(event.target.value)}
              placeholder={t("sitemap_url_placeholder")}
              className="rounded-xl border border-border bg-card px-3 py-3 text-sm outline-none"
            />
            <label className="flex items-center gap-2 rounded-xl border border-border bg-card px-3 py-3 text-sm">
              <input
                type="checkbox"
                checked={fetchRunAi}
                onChange={(event) => setFetchRunAi(event.target.checked)}
              />
              {t("run_ai_after_fetch")}
            </label>
          </div>

          <div className="rounded-xl border border-border bg-muted p-4 text-xs leading-5 text-muted-foreground">
            {singlePageOnly ? t("fetch_scope_single") : t("fetch_scope_domain")}
          </div>

          <div className="grid gap-3 sm:grid-cols-4">
            <label className="flex items-center gap-2 rounded-xl border border-border bg-card px-3 py-3 text-sm">
              <input
                type="checkbox"
                checked={singlePageOnly}
                onChange={(event) => setSinglePageOnly(event.target.checked)}
              />
              {t("single_page_only")}
            </label>
            <NumberInput
              label={t("discovery_limit")}
              value={singlePageOnly ? 1 : discoveryLimit}
              disabled={singlePageOnly}
              onChange={setDiscoveryLimit}
            />
            <NumberInput
              label={t("worker_limit")}
              value={singlePageOnly ? 1 : workerLimit}
              disabled={singlePageOnly}
              onChange={setWorkerLimit}
            />
            <NumberInput
              label={t("ai_limit")}
              value={singlePageOnly ? 1 : aiLimit}
              disabled={singlePageOnly}
              onChange={setAiLimit}
            />
          </div>

          {fetchState ? (
            <p className="rounded-xl bg-muted px-4 py-3 text-sm text-muted-foreground">
              {fetchState}
            </p>
          ) : null}
        </div>
      </section>

      <section className="overflow-hidden rounded-3xl border border-border bg-background shadow-sm">
        <div className="border-b border-border bg-muted/35 p-6">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <h2 className="flex items-center gap-2 text-xl font-semibold text-foreground">
                <Bot size={20} />
                {t("manual_run_title")}
              </h2>
              <p className="mt-1 text-sm text-muted-foreground">{t("manual_run_note")}</p>
            </div>
            <div className="flex flex-col gap-2 sm:flex-row">
              <select
                value={selectedProjectId}
                onChange={(event) => setSelectedProjectId(event.target.value)}
                className="min-w-72 rounded-xl border border-border bg-card px-3 py-2 text-sm outline-none"
              >
                {projects.map((project) => (
                  <option key={project.id} value={project.id}>
                    {project.name} · {project.domain}
                  </option>
                ))}
              </select>
              <button
                type="button"
                disabled={!selectedProjectId || isRunning}
                onClick={runEvaluation}
                className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground disabled:cursor-not-allowed disabled:opacity-60"
              >
                {isRunning ? <ArrowRight size={16} /> : <Play size={16} />}
                {isRunning ? t("running_short") : t("run")}
              </button>
            </div>
          </div>
        </div>
        {runState ? (
          <p className="m-6 rounded-xl bg-muted px-4 py-3 text-sm text-muted-foreground">
            {runState}
          </p>
        ) : null}
      </section>
    </div>
  );
}

function sanitizeSiteUrl(value: string) {
  return value.trim().replace(/[.,;]+$/u, "");
}

function NumberInput({
  label,
  value,
  disabled,
  onChange,
}: {
  label: string;
  value: number;
  disabled?: boolean;
  onChange: (value: number) => void;
}) {
  return (
    <label className="rounded-xl border border-border bg-card px-3 py-2 text-xs text-muted-foreground">
      <span>{label}</span>
      <input
        type="number"
        min={1}
        max={100}
        value={value}
        disabled={disabled}
        onChange={(event) => onChange(Math.max(1, Number(event.target.value)))}
        className="mt-1 w-full bg-transparent text-sm font-semibold text-foreground outline-none disabled:opacity-50"
      />
    </label>
  );
}
