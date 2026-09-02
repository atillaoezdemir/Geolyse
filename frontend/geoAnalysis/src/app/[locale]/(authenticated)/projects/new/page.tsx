"use client";

import { FormEvent, useMemo, useState } from "react";
import { ArrowLeft, Bot, FileText, Globe2, Save, Settings2 } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";

import { createProject } from "@/api/projects";
import { triggerProjectAnalysis } from "@/api/pipelines";
import type { ProjectCreate } from "@/api/types";
import { activeRunFromError } from "@/lib/pipeline-runs";

const defaults = { max_urls: 200, max_depth: 4, max_pdfs: 10, max_pdfs_per_page: 3, respect_robots_txt: true, request_timeout: 10, retry_count: 2, concurrency_limit: 5 };

export default function NewProjectPage() {
  const { locale } = useParams<{ locale: string }>();
  const router = useRouter();
  const de = locale === "de";
  const copy = de
    ? { back: "Zurück zu Projekten", title: "Neues Projekt", subtitle: "Definieren Sie den Analyseumfang. Alle Werte können später angepasst werden.", identity: "Projektidentität", scope: "Crawl-Umfang", limits: "Seiten- und PDF-Limits", technical: "Technische Einstellungen", save: "Entwurf speichern", start: "Speichern & Analyse starten", saving: "Wird gespeichert…", name: "Projektname", website: "Website-URL", sitemap: "Sitemap-URL", keywords: "Schlüsselwörter", hosts: "Erlaubte Hosts", include: "Einbezogene Pfade", exclude: "Ausgeschlossene Pfade", urls: "Max. URLs", depth: "Max. Tiefe", pdfs: "Max. PDFs", pdfsPerPage: "PDFs pro Seite", robots: "robots.txt beachten", timeout: "Timeout (Sek.)", retries: "Wiederholungen", concurrency: "Gleichzeitige Abrufe", hint: "Mehrere Werte durch Komma trennen." }
    : { back: "Back to projects", title: "New project", subtitle: "Define the analysis scope. Every value can be changed later.", identity: "Project identity", scope: "Crawl scope", limits: "Page and PDF limits", technical: "Technical settings", save: "Save draft", start: "Save & start analysis", saving: "Saving…", name: "Project name", website: "Website URL", sitemap: "Sitemap URL", keywords: "Keywords", hosts: "Allowed hosts", include: "Included paths", exclude: "Excluded paths", urls: "Maximum URLs", depth: "Maximum depth", pdfs: "Maximum PDFs", pdfsPerPage: "PDFs per page", robots: "Respect robots.txt", timeout: "Timeout (seconds)", retries: "Retries", concurrency: "Concurrent requests", hint: "Separate multiple values with commas." };
  const [form, setForm] = useState({ name: "", website_url: "", sitemap_url: "", keywords: "", allowed_hosts: "", include_path_prefixes: "/", exclude_path_prefixes: "", ...defaults });
  const [pending, setPending] = useState<"draft" | "start" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const suggestedName = useMemo(() => { try { return new URL(form.website_url).hostname.replace(/^www\./, "").split(".")[0]?.replace(/[-_]/g, " ") ?? ""; } catch { return ""; } }, [form.website_url]);
  const update = <K extends keyof typeof form>(key: K, value: (typeof form)[K]) => setForm((current) => ({ ...current, [key]: value }));
  const list = (value: string) => value.split(",").map((item) => item.trim()).filter(Boolean);

  async function submit(event: FormEvent, action: "draft" | "start") {
    event.preventDefault(); setPending(action); setError(null);
    try {
      const payload: ProjectCreate = { name: form.name.trim() || suggestedName || form.website_url, website_url: form.website_url.trim(), sitemap_url: form.sitemap_url.trim(), keywords: list(form.keywords), allowed_hosts: list(form.allowed_hosts), include_path_prefixes: list(form.include_path_prefixes), exclude_path_prefixes: list(form.exclude_path_prefixes), max_urls: form.max_urls, max_depth: form.max_depth, max_pdfs: form.max_pdfs, max_pdfs_per_page: form.max_pdfs_per_page, respect_robots_txt: form.respect_robots_txt, request_timeout: form.request_timeout, retry_count: form.retry_count, concurrency_limit: form.concurrency_limit };
      const project = await createProject(payload);
      if (action === "start") { const run = await triggerProjectAnalysis(project.id); router.push(`/${locale}/projects/${project.id}/analysis/${run.id}`); }
      else router.push(`/${locale}/projects/${project.id}/overview`);
    } catch (reason) { const activeRun = activeRunFromError(reason); if (activeRun?.project_id) router.push(`/${locale}/projects/${activeRun.project_id}/analysis/${activeRun.id}`); else setError(reason instanceof Error ? reason.message : "Project could not be created."); } finally { setPending(null); }
  }

  return <form className="mx-auto max-w-5xl space-y-7" onSubmit={(event) => void submit(event, "draft")}>
    <header className="flex flex-wrap items-end justify-between gap-4"><div><Link href={`/${locale}/projects`} className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary"><ArrowLeft size={16} />{copy.back}</Link><h1 className="mt-4 text-3xl font-semibold tracking-tight">{copy.title}</h1><p className="mt-2 max-w-3xl text-sm leading-6 text-muted-foreground">{copy.subtitle}</p></div><div className="rounded-2xl border border-primary/20 bg-primary/5 px-4 py-3 text-sm text-primary"><Bot className="mr-2 inline" size={16} />GEOlyse</div></header>
    <Section icon={Globe2} title={copy.identity}><Field label={copy.name}><input required value={form.name} placeholder={suggestedName || "University website"} onChange={(event) => update("name", event.target.value)} /></Field><Field label={copy.website}><input required type="url" placeholder="https://www.example.edu" value={form.website_url} onChange={(event) => update("website_url", event.target.value)} /></Field><Field label={copy.sitemap}><input type="url" placeholder="https://www.example.edu/sitemap.xml" value={form.sitemap_url} onChange={(event) => update("sitemap_url", event.target.value)} /></Field><Field label={copy.keywords} hint={copy.hint}><input value={form.keywords} onChange={(event) => update("keywords", event.target.value)} /></Field></Section>
    <Section icon={Settings2} title={copy.scope}><Field label={copy.hosts} hint={copy.hint}><input placeholder="www.example.edu, example.edu" value={form.allowed_hosts} onChange={(event) => update("allowed_hosts", event.target.value)} /></Field><Field label={copy.include} hint={copy.hint}><input value={form.include_path_prefixes} onChange={(event) => update("include_path_prefixes", event.target.value)} /></Field><Field label={copy.exclude} hint={copy.hint}><input placeholder="/admin, /login" value={form.exclude_path_prefixes} onChange={(event) => update("exclude_path_prefixes", event.target.value)} /></Field></Section>
    <Section icon={FileText} title={copy.limits}><NumberField label={copy.urls} value={form.max_urls} min={1} onChange={(value) => update("max_urls", value)} /><NumberField label={copy.depth} value={form.max_depth} min={0} onChange={(value) => update("max_depth", value)} /><NumberField label={copy.pdfs} value={form.max_pdfs} min={0} onChange={(value) => update("max_pdfs", value)} /><NumberField label={copy.pdfsPerPage} value={form.max_pdfs_per_page} min={0} onChange={(value) => update("max_pdfs_per_page", value)} /></Section>
    <Section icon={Settings2} title={copy.technical}><label className="flex min-h-12 items-center justify-between rounded-xl border bg-background px-4 text-sm font-medium"><span>{copy.robots}</span><input checked={form.respect_robots_txt} type="checkbox" className="size-4 accent-primary" onChange={(event) => update("respect_robots_txt", event.target.checked)} /></label><NumberField label={copy.timeout} value={form.request_timeout} min={1} onChange={(value) => update("request_timeout", value)} /><NumberField label={copy.retries} value={form.retry_count} min={0} onChange={(value) => update("retry_count", value)} /><NumberField label={copy.concurrency} value={form.concurrency_limit} min={1} onChange={(value) => update("concurrency_limit", value)} /></Section>
    {error ? <p role="alert" className="rounded-xl border border-destructive/30 bg-destructive/5 p-4 text-sm text-destructive">{error}</p> : null}
    <footer className="flex flex-wrap justify-end gap-3 border-t pt-6"><button disabled={pending !== null} className="inline-flex items-center gap-2 rounded-xl border px-4 py-3 text-sm font-medium hover:bg-muted disabled:opacity-50" type="submit"><Save size={16} />{pending === "draft" ? copy.saving : copy.save}</button><button disabled={pending !== null} onClick={(event) => void submit(event, "start")} className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:opacity-50" type="button"><Bot size={16} />{pending === "start" ? copy.saving : copy.start}</button></footer>
  </form>;
}

function Section({ icon: Icon, title, children }: { icon: typeof Globe2; title: string; children: React.ReactNode }) { return <section className="rounded-3xl border bg-card p-5 shadow-sm sm:p-7"><h2 className="mb-5 flex items-center gap-2 text-lg font-semibold"><span className="rounded-lg bg-primary/10 p-2 text-primary"><Icon size={17} /></span>{title}</h2><div className="grid gap-4 md:grid-cols-2">{children}</div></section>; }
function Field({ label, hint, children }: { label: string; hint?: string; children: React.ReactNode }) { return <label className="grid gap-2 text-sm font-medium"><span>{label}</span>{children}{hint ? <span className="text-xs font-normal text-muted-foreground">{hint}</span> : null}</label>; }
function NumberField({ label, value, min, onChange }: { label: string; value: number; min: number; onChange: (value: number) => void }) { return <Field label={label}><input className="w-full" min={min} type="number" value={value} onChange={(event) => onChange(Number(event.target.value))} /></Field>; }
