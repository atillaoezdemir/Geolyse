"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";
import { ArrowLeft, Bot, FileText, Globe2, HelpCircle, Save, Settings2 } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";

import { createProject } from "@/api/projects";
import { triggerProjectAnalysis } from "@/api/pipelines";
import type { ProjectCreate } from "@/api/types";
import { activeRunFromError } from "@/lib/pipeline-runs";

const defaults = {
  max_urls: 200,
  max_depth: 4,
  max_pdfs: 10,
  max_pdfs_per_page: 3,
  worker_limit: 20,
  ai_limit: 20,
  request_timeout: 10,
  retry_count: 2,
  concurrency_limit: 5,
};

export default function NewProjectPage() {
  const { locale } = useParams<{ locale: string }>();
  const router = useRouter();
  const t = useTranslations("project_new");
  const [form, setForm] = useState({
    name: "",
    website_url: "",
    sitemap_url: "",
    keywords: "",
    allowed_hosts: "",
    include_path_prefixes: "/",
    exclude_path_prefixes: "",
    ...defaults,
  });
  const [pending, setPending] = useState<"draft" | "start" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copilotDraft, setCopilotDraft] = useState(false);
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get("copilot") !== "1") return;
    const validUrl = (value: string | null) => {
      if (!value) return "";
      try {
        const parsed = new URL(value);
        return ["http:", "https:"].includes(parsed.protocol) ? parsed.toString() : "";
      } catch {
        return "";
      }
    };
    const boundedNumber = (key: string, fallback: number, min: number, max: number) => {
      const value = Number(params.get(key));
      return Number.isInteger(value) && value >= min && value <= max ? value : fallback;
    };
    setForm((current) => ({
      ...current,
      name: params.get("name")?.trim().slice(0, 255) || current.name,
      website_url: validUrl(params.get("website_url")) || current.website_url,
      sitemap_url: validUrl(params.get("sitemap_url")) || current.sitemap_url,
      keywords: params.get("keywords")?.slice(0, 1_000) || current.keywords,
      allowed_hosts: params.get("allowed_hosts")?.slice(0, 1_000) || current.allowed_hosts,
      include_path_prefixes: params.get("include_path_prefixes")?.slice(0, 1_000) || current.include_path_prefixes,
      exclude_path_prefixes: params.get("exclude_path_prefixes")?.slice(0, 1_000) || current.exclude_path_prefixes,
      max_urls: boundedNumber("max_urls", current.max_urls, 1, 100_000),
      max_depth: boundedNumber("max_depth", current.max_depth, 0, 100),
      max_pdfs: boundedNumber("max_pdfs", current.max_pdfs, 0, 10_000),
    }));
    setCopilotDraft(true);
  }, []);
  const suggestedName = useMemo(() => {
    try {
      return new URL(form.website_url).hostname.replace(/^www\./, "").split(".")[0]?.replace(/[-_]/g, " ") ?? "";
    } catch {
      return "";
    }
  }, [form.website_url]);
  const update = <K extends keyof typeof form>(key: K, value: (typeof form)[K]) =>
    setForm((current) => ({ ...current, [key]: value }));
  const list = (value: string) => value.split(",").map((item) => item.trim()).filter(Boolean);

  async function submit(event: FormEvent, action: "draft" | "start") {
    event.preventDefault();
    setPending(action);
    setError(null);
    try {
      const payload: ProjectCreate = {
        name: form.name.trim() || suggestedName || form.website_url,
        website_url: form.website_url.trim(),
        sitemap_url: form.sitemap_url.trim(),
        keywords: list(form.keywords),
        allowed_hosts: list(form.allowed_hosts),
        include_path_prefixes: list(form.include_path_prefixes),
        exclude_path_prefixes: list(form.exclude_path_prefixes),
        max_urls: form.max_urls,
        max_depth: form.max_depth,
        max_pdfs: form.max_pdfs,
        max_pdfs_per_page: form.max_pdfs_per_page,
        worker_limit: form.worker_limit,
        ai_limit: form.ai_limit,
        respect_robots_txt: true,
        request_timeout: form.request_timeout,
        retry_count: form.retry_count,
        concurrency_limit: form.concurrency_limit,
      };
      const project = await createProject(payload);
      if (action === "start") {
        const run = await triggerProjectAnalysis(project.id);
        router.push(`/${locale}/projects/${project.id}/analysis/${run.id}`);
      } else {
        router.push(`/${locale}/projects/${project.id}/overview`);
      }
    } catch (reason) {
      const activeRun = activeRunFromError(reason);
      if (activeRun?.project_id) {
        router.push(`/${locale}/projects/${activeRun.project_id}/analysis/${activeRun.id}`);
      } else {
        setError(reason instanceof Error ? reason.message : t("create_failed"));
      }
    } finally {
      setPending(null);
    }
  }

  return (
    <form className="w-full space-y-6 pb-8 md:space-y-8" onSubmit={(event) => void submit(event, "draft")}>
      <header className="flex flex-wrap items-end justify-between gap-4 rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div>
          <Link href={`/${locale}/projects`} className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary"><ArrowLeft size={16} />{t("back")}</Link>
          <h1 className="mt-4 text-3xl font-semibold tracking-tight">{t("title")}</h1>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-muted-foreground">{t("subtitle")}</p>
        </div>
        <div className="rounded-2xl border border-primary/20 bg-primary/5 px-4 py-3 text-sm text-primary"><Bot className="mr-2 inline" size={16} />GEOlyse</div>
      </header>
      {copilotDraft && <p className="rounded-2xl border border-primary/25 bg-primary/5 px-4 py-3 text-sm text-primary">{t("copilot_draft")}</p>}

      <div className="grid gap-6 xl:grid-cols-2">
        <Section icon={Globe2} title={t("identity_title")}>
          <Field label={t("name_label")} tooltip={t("name_tooltip")}><input required placeholder={suggestedName || t("name_placeholder")} value={form.name} onChange={(event) => update("name", event.target.value)} /></Field>
          <Field label={t("website_label")} tooltip={t("website_tooltip")}><input required type="url" placeholder="https://www.example.edu" value={form.website_url} onChange={(event) => update("website_url", event.target.value)} /></Field>
          <Field label={t("sitemap_label")} tooltip={t("sitemap_tooltip")}><input type="url" placeholder="https://www.example.edu/sitemap.xml" value={form.sitemap_url} onChange={(event) => update("sitemap_url", event.target.value)} /></Field>
          <Field label={t("keywords_label")} tooltip={t("keywords_tooltip")}><input placeholder={t("list_placeholder")} value={form.keywords} onChange={(event) => update("keywords", event.target.value)} /></Field>
        </Section>

        <Section icon={Settings2} title={t("scope_title")}>
          <Field label={t("hosts_label")} tooltip={t("hosts_tooltip")}><input placeholder="www.example.edu, example.edu" value={form.allowed_hosts} onChange={(event) => update("allowed_hosts", event.target.value)} /></Field>
          <Field label={t("include_label")} tooltip={t("include_tooltip")}><input value={form.include_path_prefixes} onChange={(event) => update("include_path_prefixes", event.target.value)} /></Field>
          <Field label={t("exclude_label")} tooltip={t("exclude_tooltip")}><input placeholder="/admin, /login" value={form.exclude_path_prefixes} onChange={(event) => update("exclude_path_prefixes", event.target.value)} /></Field>
        </Section>
      </div>

      <Section icon={FileText} title={t("limits_title")} columnsClassName="md:grid-cols-2 xl:grid-cols-3">
        <NumberField label={t("urls_label")} tooltip={t("urls_tooltip")} value={form.max_urls} min={1} onChange={(value) => update("max_urls", value)} />
        <NumberField label={t("depth_label")} tooltip={t("depth_tooltip")} value={form.max_depth} min={0} onChange={(value) => update("max_depth", value)} />
        <NumberField label={t("pdfs_label")} tooltip={t("pdfs_tooltip")} value={form.max_pdfs} min={0} onChange={(value) => update("max_pdfs", value)} />
        <NumberField label={t("pdfs_per_page_label")} tooltip={t("pdfs_per_page_tooltip")} value={form.max_pdfs_per_page} min={0} onChange={(value) => update("max_pdfs_per_page", value)} />
        <NumberField label={t("worker_limit_label")} tooltip={t("worker_limit_tooltip")} value={form.worker_limit} min={1} onChange={(value) => update("worker_limit", value)} />
        <NumberField label={t("ai_limit_label")} tooltip={t("ai_limit_tooltip")} value={form.ai_limit} min={1} onChange={(value) => update("ai_limit", value)} />
      </Section>

      <Section icon={Settings2} title={t("technical_title")} columnsClassName="md:grid-cols-3">
        <NumberField label={t("timeout_label")} tooltip={t("timeout_tooltip")} value={form.request_timeout} min={1} onChange={(value) => update("request_timeout", value)} />
        <NumberField label={t("retries_label")} tooltip={t("retries_tooltip")} value={form.retry_count} min={0} onChange={(value) => update("retry_count", value)} />
        <NumberField label={t("concurrency_label")} tooltip={t("concurrency_tooltip")} value={form.concurrency_limit} min={1} onChange={(value) => update("concurrency_limit", value)} />
      </Section>

      {error ? <p role="alert" className="rounded-xl border border-destructive/30 bg-destructive/5 p-4 text-sm text-destructive">{error}</p> : null}
      <footer className="flex flex-wrap justify-end gap-3 border-t pt-6">
        <button disabled={pending !== null} className="inline-flex items-center gap-2 rounded-xl border px-4 py-3 text-sm font-medium hover:bg-muted disabled:opacity-50" type="submit"><Save size={16} />{pending === "draft" ? t("saving") : t("save")}</button>
        <button disabled={pending !== null} onClick={(event) => void submit(event, "start")} className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:opacity-50" type="button"><Bot size={16} />{pending === "start" ? t("saving") : t("start")}</button>
      </footer>
    </form>
  );
}

function Section({ icon: Icon, title, children, columnsClassName = "md:grid-cols-2" }: { icon: typeof Globe2; title: string; children: React.ReactNode; columnsClassName?: string }) {
  return <section className="rounded-3xl border bg-card p-5 shadow-sm sm:p-7"><h2 className="mb-5 flex items-center gap-2 text-lg font-semibold"><span className="rounded-lg bg-primary/10 p-2 text-primary"><Icon size={17} /></span>{title}</h2><div className={`grid gap-4 ${columnsClassName}`}>{children}</div></section>;
}

function Field({ label, tooltip, children }: { label: string; tooltip: string; children: React.ReactNode }) {
  return <label className="grid gap-1.5 text-sm font-medium"><span className="flex items-center gap-1.5">{label}<span className="group relative inline-flex"><HelpCircle className="size-3.5 cursor-help text-muted-foreground/60 transition-colors hover:text-primary" aria-label={tooltip} /><span className="pointer-events-none absolute left-0 top-full z-50 mt-1.5 hidden w-64 rounded-xl border bg-popover p-2.5 text-xs font-normal leading-relaxed text-popover-foreground shadow-xl group-hover:block">{tooltip}</span></span></span>{children}</label>;
}

function NumberField({ label, tooltip, value, min, onChange }: { label: string; tooltip: string; value: number; min: number; onChange: (value: number) => void }) {
  return <Field label={label} tooltip={tooltip}><input min={min} type="number" value={value} onChange={(event) => onChange(Number(event.target.value))} /></Field>;
}
