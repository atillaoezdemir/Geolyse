"use client";

import { ArrowDown, ArrowUp, FileText, FileType2, Plus, Search, Settings2, SlidersHorizontal, Trash2, X } from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";

import { getProjectReportPages, getProjectReportPdfs } from "@/api/reports";
import { addProjectUrl, getProjectUrlScope, removeProjectUrl, restoreProjectUrlExclusion } from "@/api/projects";
import type { ProjectUrlScope, ReportPageList, ReportPdfList } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { AppSelect } from "@/components/ui/app-select";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

type Tab = "pages" | "pdfs";
const PAGE_COLUMNS = ["score", "source", "status", "pdfs", "last"];
const PDF_COLUMNS = ["score", "status", "sources", "pages", "quality"];

export default function ResearchPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>(); const router = useRouter(); const query = useSearchParams();
  const isDe = locale === "de";
  const tab: Tab = query.get("tab") === "pdfs" ? "pdfs" : "pages";
  const [search, setSearch] = useState(""); const [debouncedSearch, setDebouncedSearch] = useState("");
  const [page, setPage] = useState(1); const [pageSize, setPageSize] = useState(25); const [sort, setSort] = useState("title"); const [direction, setDirection] = useState<"asc" | "desc">("asc");
  const [columns, setColumns] = useState(tab === "pages" ? PAGE_COLUMNS : PDF_COLUMNS);
  const [scopeOpen, setScopeOpen] = useState(false); const [addOpen, setAddOpen] = useState(false);
  const scope = useResource<ProjectUrlScope>(useCallback(() => getProjectUrlScope(id), [id]), Boolean(id) && tab === "pages");
  useEffect(() => { setPage(1); setColumns(tab === "pages" ? PAGE_COLUMNS : PDF_COLUMNS); }, [tab]);
  useEffect(() => { const timer = window.setTimeout(() => { setDebouncedSearch(search); setPage(1); }, 280); return () => window.clearTimeout(timer); }, [search]);
  const pages = useResource<ReportPageList>(useCallback(() => getProjectReportPages({ projectId: id, search: debouncedSearch, limit: pageSize, offset: (page - 1) * pageSize, sortBy: sort, sortDirection: direction }), [id, debouncedSearch, pageSize, page, sort, direction]), Boolean(id) && tab === "pages");
  const pdfs = useResource<ReportPdfList>(useCallback(() => getProjectReportPdfs({ projectId: id, search: debouncedSearch, limit: pageSize, offset: (page - 1) * pageSize }), [id, debouncedSearch, pageSize, page]), Boolean(id) && tab === "pdfs");
  const resource = tab === "pages" ? pages : pdfs;
  const switchTab = (next: Tab) => router.replace(`/${locale}/projects/${id}/research?tab=${next}`, { scroll: false });
  const toggleSort = (key: string) => { setPage(1); setDirection((current) => sort === key && current === "asc" ? "desc" : "asc"); setSort(key); };
  if (resource.error && !resource.data) return <ResourceState loading={false} error={resource.error} onRetry={resource.reload} />;
  if (resource.isLoading && !resource.data) return <ResourceState loading error={null} />;
  return <div className="space-y-5"><div className="inline-flex rounded-xl bg-muted p-1"><TabButton active={tab === "pages"} icon={FileText} onClick={() => switchTab("pages")}>{isDe ? "Seiten & URLs" : "Pages & URLs"}</TabButton><TabButton active={tab === "pdfs"} icon={FileType2} onClick={() => switchTab("pdfs")}>{isDe ? "PDF-Bibliothek" : "PDF library"}</TabButton></div>
    {tab === "pages" && pages.data ? <PageKpis data={pages.data} isDe={isDe} /> : null}{tab === "pdfs" && pdfs.data ? <PdfKpis data={pdfs.data} isDe={isDe} /> : null}
    <section className="overflow-hidden rounded-3xl border bg-card shadow-sm"><div className="flex flex-wrap items-center justify-between gap-3 border-b px-6 py-5"><div><h2 className="text-lg font-semibold">{tab === "pages" ? (isDe ? "Seiten-Inventar" : "Page inventory") : (isDe ? "PDF-Bibliothek" : "PDF library")}</h2><p className="mt-1 text-sm text-muted-foreground">{tab === "pages" ? `${pages.data?.total_pages ?? 0} ${isDe ? "erfasste Seiten" : "page records"}` : `${pdfs.data?.total ?? 0} ${isDe ? "PDF-Dokumente" : "PDF documents"}`}</p></div><div className="flex flex-wrap gap-2">{tab === "pages" ? <><button onClick={() => setScopeOpen(true)} className="inline-flex items-center gap-2 rounded-xl border px-3 py-2 text-sm"><Settings2 size={16}/>{isDe ? "URLs verwalten" : "Manage URLs"}</button><button onClick={() => setAddOpen(true)} className="inline-flex items-center gap-2 rounded-xl bg-primary px-3 py-2 text-sm font-medium text-primary-foreground"><Plus size={16}/>{isDe ? "URL hinzufügen" : "Add URL"}</button></> : null}<label className="relative"><span className="sr-only">{isDe ? "Suche" : "Search"}</span><Search className="absolute left-3 top-3 text-muted-foreground" size={16} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder={tab === "pages" ? (isDe ? "Seiten durchsuchen…" : "Search pages") : (isDe ? "PDFs durchsuchen…" : "Search PDFs")} className="w-56 pl-9" /></label><ColumnMenu columns={columns} all={tab === "pages" ? PAGE_COLUMNS : PDF_COLUMNS} isDe={isDe} onToggle={(column) => setColumns((current) => current.includes(column) ? current.filter((item) => item !== column) : [...current, column])} /></div></div>{resource.isLoading ? <div className="h-1 bg-muted"><div className="h-full w-1/3 animate-pulse bg-primary" /></div> : null}
      {tab === "pages" && pages.data ? <PagesTable data={pages.data} columns={columns} locale={locale} projectId={id} sort={sort} direction={direction} isDe={isDe} onSort={toggleSort} manualUrls={new Set((scope.data?.rules || []).filter((rule) => rule.rule_type === "include").map((rule) => rule.url))} onRemove={async (urlId) => { await removeProjectUrl(id, urlId); await Promise.all([pages.reload(), scope.reload()]); }} /> : null}{tab === "pdfs" && pdfs.data ? <PdfsTable data={pdfs.data} columns={columns} locale={locale} projectId={id} isDe={isDe} /> : null}
      <Pagination total={tab === "pages" ? pages.data?.total_pages ?? 0 : pdfs.data?.total ?? 0} page={page} size={pageSize} isDe={isDe} onPage={setPage} onSize={(size) => { setPageSize(size); setPage(1); }} />
    </section>{scopeOpen ? <UrlScopeModal scope={scope.data} isDe={isDe} onClose={() => setScopeOpen(false)} onRestore={async (ruleId) => { await restoreProjectUrlExclusion(id, ruleId); await scope.reload(); }} /> : null}{addOpen ? <AddUrlModal isDe={isDe} onClose={() => setAddOpen(false)} onAdd={async (url, mode) => { await addProjectUrl(id, url, mode); await Promise.all([pages.reload(), scope.reload()]); setAddOpen(false); }} /> : null}</div>;
}

function ModalShell({ children, onClose }: { children: React.ReactNode; onClose: () => void }) { return <div className="fixed inset-0 z-50 flex items-center justify-center p-4"><button className="absolute inset-0 bg-black/45 backdrop-blur-sm" onClick={onClose} aria-label="Close"/><div className="relative w-full max-w-2xl rounded-3xl border bg-card p-6 shadow-2xl">{children}</div></div>; }
function AddUrlModal({ isDe, onClose, onAdd }: { isDe: boolean; onClose: () => void; onAdd: (url: string, mode: "now" | "queue") => Promise<void> }) { const [url, setUrl] = useState(""); const [mode, setMode] = useState<"now" | "queue">("queue"); const [saving, setSaving] = useState(false); const [error, setError] = useState<string | null>(null); return <ModalShell onClose={onClose}><div className="flex items-start justify-between gap-4"><div><h3 className="text-lg font-semibold">{isDe ? "URL hinzufügen" : "Add URL"}</h3><p className="mt-1 text-sm text-muted-foreground">{isDe ? "Nur HTTP(S)-URLs innerhalb der erlaubten Hosts." : "Only HTTP(S) URLs within the allowed hosts."}</p></div><button onClick={onClose}><X size={18}/></button></div><input autoFocus value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://example.com/page" className="mt-5 w-full"/><div className="mt-4 grid gap-2 sm:grid-cols-2"><button onClick={() => setMode("queue")} className={cn("rounded-xl border p-3 text-left", mode === "queue" && "border-primary bg-primary/5")}><b>{isDe ? "In Warteschlange" : "Queue"}</b><span className="mt-1 block text-xs text-muted-foreground">{isDe ? "Beim nächsten vollständigen Lauf priorisieren." : "Prioritize in the next full analysis."}</span></button><button onClick={() => setMode("now")} className={cn("rounded-xl border p-3 text-left", mode === "now" && "border-primary bg-primary/5")}><b>{isDe ? "Jetzt analysieren" : "Analyze now"}</b><span className="mt-1 block text-xs text-muted-foreground">{isDe ? "Nur diese URL crawlen und bewerten." : "Crawl and evaluate only this URL."}</span></button></div>{error ? <p className="mt-3 text-sm text-destructive">{error}</p> : null}<button disabled={!url || saving} onClick={async () => { setSaving(true); setError(null); try { await onAdd(url, mode); } catch (e) { setError(e instanceof Error ? e.message : "Request failed"); setSaving(false); } }} className="mt-5 w-full rounded-xl bg-primary px-4 py-2.5 font-medium text-primary-foreground disabled:opacity-50">{saving ? (isDe ? "Wird gespeichert…" : "Saving…") : (isDe ? "URL speichern" : "Save URL")}</button></ModalShell>; }
function UrlScopeModal({ scope, isDe, onClose, onRestore }: { scope?: ProjectUrlScope | null; isDe: boolean; onClose: () => void; onRestore: (id: string) => Promise<void> }) { const includes = scope?.rules.filter((rule) => rule.rule_type === "include") || []; const excludes = scope?.rules.filter((rule) => rule.rule_type === "exclude") || []; return <ModalShell onClose={onClose}><div className="flex items-center justify-between"><div><h3 className="text-lg font-semibold">{isDe ? "URL-Verwaltung" : "URL management"}</h3><p className="mt-1 text-sm text-muted-foreground">{isDe ? "Manuelle URLs bleiben Teil des Projektumfangs." : "Manual URLs remain in the project scope."}</p></div><button onClick={onClose}><X size={18}/></button></div><ScopeList title={isDe ? "Manuell eingeschlossen" : "Manually included"} rules={includes} empty={isDe ? "Keine manuellen URLs." : "No manual URLs."} /><ScopeList title={isDe ? "Ausgeschlossen" : "Excluded"} rules={excludes} empty={isDe ? "Keine ausgeschlossenen URLs." : "No excluded URLs."} action={isDe ? "Wiederherstellen" : "Restore"} onAction={onRestore} /></ModalShell>; }
function ScopeList({ title, rules, empty, action, onAction }: { title: string; rules: ProjectUrlScope["rules"]; empty: string; action?: string; onAction?: (id: string) => Promise<void> }) { return <section className="mt-6"><h4 className="text-sm font-semibold">{title}</h4>{rules.length ? <ul className="mt-2 divide-y rounded-xl border">{rules.map((rule) => <li key={rule.id} className="flex items-center gap-3 px-3 py-3"><span className="min-w-0 flex-1 truncate text-sm">{rule.url}</span>{action && onAction ? <button onClick={() => void onAction(rule.id)} className="rounded-lg border px-2 py-1 text-xs font-medium">{action}</button> : null}</li>)}</ul> : <p className="mt-2 text-sm text-muted-foreground">{empty}</p>}</section>; }

function cleanPdfTitle(title: string | null | undefined, fileName: string | null | undefined, url: string): string {
  if (title && title.trim() && title.toLowerCase() !== "untitled pdf") return title;
  if (fileName && fileName.trim()) return fileName;
  try {
    const urlObj = new URL(url);
    const last = urlObj.pathname.split("/").filter(Boolean).pop();
    if (last) {
      return decodeURIComponent(last.replace(/\.pdf$/i, ""));
    }
  } catch {
    // fallback
  }
  return title || "PDF Document";
}

function TabButton({ active, icon: Icon, onClick, children }: { active: boolean; icon: typeof FileText; onClick: () => void; children: React.ReactNode }) { return <button onClick={onClick} className={cn("inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-colors", active ? "bg-card text-primary shadow-sm" : "text-muted-foreground hover:text-foreground")}><Icon size={16} />{children}</button>; }
function PageKpis({ data, isDe }: { data: ReportPageList; isDe: boolean }) {
  const coverage = data.project_total_pages ? Math.round((data.page_score_count / data.project_total_pages) * 100) : 0;
  return (
    <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
      <Kpi label={isDe ? "Projekt-Score" : "Project score"} value={score(data.page_score_average)} tone="primary" />
      <Kpi
        label={isDe ? "Bewertungsabdeckung" : "Score coverage"}
        value={`${coverage}%`}
        note={isDe ? `${data.page_score_count}/${data.project_total_pages} bewertet` : `${data.page_score_count}/${data.project_total_pages} scored`}
      />
      <Kpi
        label={isDe ? "Erfolgreich gecrawlt" : "Crawled successfully"}
        value={`${data.status_counts.done}/${data.project_total_pages}`}
        note={data.status_counts.failed ? `${data.status_counts.failed} ${isDe ? "fehlgeschlagen" : "failed"}` : (isDe ? "Keine Fehler" : "No failures")}
        tone={data.status_counts.failed ? "warning" : "success"}
      />
      <Kpi
        label={isDe ? "Ausstehende Bewertung" : "Needs evaluation"}
        value={String(Math.max(0, data.project_total_pages - data.page_score_count))}
        note={isDe ? "Seiten ohne berechneten Score" : "Pages without usable score"}
      />
    </section>
  );
}

function PdfKpis({ data, isDe }: { data: ReportPdfList; isDe: boolean }) {
  const counts = data.status_counts;
  return (
    <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
      <Kpi label={isDe ? "PDF-Qualitätsindex" : "PDF quality score"} value={score(data.score_average)} tone="primary" />
      <Kpi
        label={isDe ? "Bewertete PDFs" : "Evaluated PDFs"}
        value={`${counts.scored}/${counts.total}`}
        note={isDe ? "Vollständig evaluierte PDFs" : "Completed PDF evaluations"}
      />
      <Kpi
        label={isDe ? "Verarbeitete Dokumente" : "Processed documents"}
        value={`${counts.done}/${counts.total}`}
        note={counts.failed ? `${counts.failed} ${isDe ? "fehlgeschlagen" : "failed"}` : (isDe ? "Keine Fehler" : "No failures")}
        tone={counts.failed ? "warning" : "success"}
      />
      <Kpi
        label={isDe ? "In Warteschlange" : "Awaiting work"}
        value={String(counts.pending + counts.processing)}
        note={isDe ? "Ausstehend oder in Bearbeitung" : "Pending or processing"}
      />
    </section>
  );
}

function Kpi({ label, value, note, tone = "default" }: { label: string; value: string; note?: string; tone?: "default" | "primary" | "success" | "warning" }) {
  return (
    <article className={cn("rounded-2xl border bg-card p-5 shadow-sm", tone === "success" && "border-emerald-500/30", tone === "warning" && "border-amber-500/30", tone === "primary" && "border-primary/30 bg-primary/[0.03]")}>
      <p className="text-sm text-muted-foreground">{label}</p>
      <p className={cn("mt-2 font-semibold", tone === "primary" ? "text-5xl text-primary" : "text-3xl", tone === "success" && "text-emerald-600 dark:text-emerald-400", tone === "warning" && "text-amber-600 dark:text-amber-400")}>{value}</p>
      {note ? <p className="mt-2 text-xs text-muted-foreground">{note}</p> : null}
    </article>
  );
}

function ColumnMenu({ columns, all, isDe, onToggle }: { columns: string[]; all: string[]; isDe: boolean; onToggle: (column: string) => void }) {
  const columnLabels: Record<string, string> = isDe ? {
    score: "Score",
    source: "Quelle",
    status: "Status",
    pdfs: "PDF-Anzahl",
    last: "Letzte Analyse",
    sources: "Verlinkt auf (Webseiten)",
    pages: "PDF-Seiten",
    quality: "Extraktionsqualität",
  } : {
    score: "Score",
    source: "Source",
    status: "Status",
    pdfs: "PDF Count",
    last: "Last Analysis",
    sources: "Linked on (Web Pages)",
    pages: "Doc Pages",
    quality: "Extraction Quality",
  };
  const ref = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const close = (event: MouseEvent) => { if (ref.current && !ref.current.contains(event.target as Node)) ref.current.open = false; };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);
  return (
    <details ref={ref} className="relative">
      <summary className="flex cursor-pointer list-none items-center gap-2 rounded-xl border px-3 py-2.5 text-sm font-medium">
        <SlidersHorizontal size={16} />{isDe ? "Spalten" : "Columns"}
      </summary>
      <div className="absolute right-0 z-20 mt-2 w-56 rounded-xl border bg-popover p-2 shadow-xl">
        {all.map((column) => (
          <label key={column} className="flex items-center gap-2 rounded-lg px-2 py-2 text-sm hover:bg-muted">
            <input type="checkbox" checked={columns.includes(column)} onChange={() => onToggle(column)} />
            {columnLabels[column] || column}
          </label>
        ))}
      </div>
    </details>
  );
}

function PagesTable({ data, columns, locale, projectId, sort, direction, isDe, onSort, manualUrls, onRemove }: { data: ReportPageList; columns: string[]; locale: string; projectId: string; sort: string; direction: string; isDe: boolean; onSort: (key: string) => void; manualUrls: Set<string>; onRemove: (id: string) => Promise<void> }) {
  const visible = new Set(columns);
  const head = (key: string, label: string) => (
    <th onClick={() => onSort(key)} className="cursor-pointer whitespace-nowrap px-4 py-3 font-medium hover:text-foreground">
      {label}{sort === key ? direction === "asc" ? <ArrowUp className="ml-1 inline" size={12} /> : <ArrowDown className="ml-1 inline" size={12} /> : null}
    </th>
  );
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[820px] text-left text-sm">
        <thead className="bg-muted/60 text-xs uppercase tracking-wide text-muted-foreground">
          <tr>
            {head("title", isDe ? "Seite" : "Page")}
            {visible.has("score") && head("score", "Score")}
            {visible.has("source") && <th className="px-4 py-3">{isDe ? "Quelle" : "Source"}</th>}
            {visible.has("status") && head("crawl_status", "Status")}
            {visible.has("pdfs") && head("pdf_count", "PDFs")}
            {visible.has("last") && head("last_analyzed", isDe ? "Letzte Analyse" : "Last analysis")}
            <th className="px-4 py-3">{isDe ? "Aktion" : "Action"}</th>
          </tr>
        </thead>
        <tbody className="divide-y">
          {data.pages.map((row) => (
            <tr key={row.page_id} className="hover:bg-muted/50">
              <td className="max-w-96 px-6 py-4">
                <Link href={`/${locale}/projects/${projectId}/research/pages/${row.page_id}`}>
                  <p className="truncate font-medium">{row.title || row.h1 || new URL(row.url).hostname}</p>
                  <p className="mt-1 truncate text-xs text-muted-foreground">{row.url}{manualUrls.has(row.url) ? <span className="ml-2 rounded bg-primary/10 px-1.5 py-0.5 text-primary">{isDe ? "Manuell" : "Manual"}</span> : null}</p>
                </Link>
              </td>
              {visible.has("score") && <td className="px-4 py-4 font-semibold">{score(row.score)}</td>}
              {visible.has("source") && (
                <td className="px-4 py-4 text-xs">
                  {row.page_content_evaluation ? "HTML + PDF" : row.score ? "HTML" : (isDe ? "Nicht bewertet" : "Not evaluated")}
                </td>
              )}
              {visible.has("status") && <td className="px-4 py-4"><Status value={row.status} isDe={isDe} /></td>}
              {visible.has("pdfs") && <td className="px-4 py-4">{row.pdf_overview?.pdf_count ?? 0}</td>}
              {visible.has("last") && <td className="px-4 py-4 text-xs text-muted-foreground">{formatTimestamp(row.last_analyzed, locale)}</td>}
              <td className="px-4 py-4"><button onClick={() => { if (window.confirm(isDe ? "Diese URL dauerhaft aus dem Projekt entfernen?" : "Remove this URL permanently from the project?")) void onRemove(row.page_id); }} className="rounded p-2 text-muted-foreground hover:bg-destructive/10 hover:text-destructive" aria-label={isDe ? "URL entfernen" : "Remove URL"}><Trash2 size={16}/></button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function PdfsTable({ data, columns, locale, projectId, isDe }: { data: ReportPdfList; columns: string[]; locale: string; projectId: string; isDe: boolean }) {
  const visible = new Set(columns);
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[760px] text-left text-sm">
        <thead className="bg-muted/60 text-xs uppercase tracking-wide text-muted-foreground">
          <tr>
            <th className="px-6 py-3">{isDe ? "Dokument" : "Document"}</th>
            {visible.has("score") && <th className="px-4 py-3">Score</th>}
            {visible.has("status") && <th className="px-4 py-3">Status</th>}
            {visible.has("sources") && <th className="px-4 py-3" title={isDe ? "Anzahl der Webseiten, die auf dieses PDF verlinken" : "Number of web pages linking to this PDF"}>{isDe ? "Verlinkt auf" : "Linked On"}</th>}
            {visible.has("pages") && <th className="px-4 py-3" title={isDe ? "Gesamtseiten in diesem PDF-Dokument" : "Total pages inside this PDF document"}>{isDe ? "Seiten" : "Doc Pages"}</th>}
            {visible.has("quality") && <th className="px-4 py-3">{isDe ? "Extraktion" : "Extraction"}</th>}
          </tr>
        </thead>
        <tbody className="divide-y">
          {data.documents.map((pdf) => {
            const title = cleanPdfTitle(pdf.title, pdf.file_name, pdf.url);
            return (
              <tr key={pdf.pdf_document_id} className="hover:bg-muted/50">
                <td className="max-w-96 px-6 py-4">
                  <Link href={`/${locale}/projects/${projectId}/research/pdfs/${pdf.pdf_document_id}`}>
                    <p className="truncate font-medium text-foreground">{title}</p>
                    <p className="mt-1 truncate text-xs text-muted-foreground">{pdf.url}</p>
                  </Link>
                </td>
                {visible.has("score") && (
                  <td className="px-4 py-4 font-semibold">
                    {pdf.score !== null ? (
                      <span className="rounded-full bg-primary/10 px-2.5 py-1 text-xs font-bold text-primary">
                        {score(pdf.score)}
                      </span>
                    ) : (
                      "—"
                    )}
                  </td>
                )}
                {visible.has("status") && (
                  <td className="px-4 py-4">
                    <Status value={pdf.document_status} isDe={isDe} />
                  </td>
                )}
                {visible.has("sources") && (
                  <td className="px-4 py-4">
                    <span className="inline-flex items-center gap-1 rounded-md bg-muted/60 px-2 py-0.5 text-xs font-medium text-muted-foreground">
                      {pdf.source_page_count} {pdf.source_page_count === 1 ? (isDe ? "Seite" : "page") : (isDe ? "Seiten" : "pages")}
                    </span>
                  </td>
                )}
                {visible.has("pages") && (
                  <td className="px-4 py-4 text-xs font-medium text-muted-foreground">
                    {pdf.page_count !== null && pdf.page_count !== undefined ? `${pdf.page_count} ${isDe ? "S." : "pgs"}` : "—"}
                  </td>
                )}
                {visible.has("quality") && (
                  <td className="px-4 py-4">
                    <span
                      className={cn(
                        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold",
                        pdf.extraction_complete
                          ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"
                          : "bg-amber-500/10 text-amber-700 dark:text-amber-300",
                      )}
                    >
                      {pdf.extraction_complete ? (isDe ? "Abgeschlossen" : "Complete") : (isDe ? "Ausstehend" : "Pending")}
                    </span>
                  </td>
                )}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function Pagination({ total, page, size, isDe, onPage, onSize }: { total: number; page: number; size: number; isDe: boolean; onPage: (page: number) => void; onSize: (size: number) => void }) {
  const pages = Math.max(1, Math.ceil(total / size));
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-t px-6 py-4 text-sm">
      <span className="text-muted-foreground">
        {total} {isDe ? "Ergebnisse" : "results"} · {isDe ? "Seite" : "Page"} {page} {isDe ? "von" : "of"} {pages}
      </span>
      <div className="flex items-center gap-2">
        <AppSelect
          value={String(size)}
          onValueChange={(value) => onSize(Number(value))}
          buttonClassName="rounded-lg py-2 text-xs"
          options={[
            { value: "25", label: isDe ? "25 / Seite" : "25 / page" },
            { value: "50", label: isDe ? "50 / Seite" : "50 / page" },
            { value: "100", label: isDe ? "100 / Seite" : "100 / page" },
          ]}
        />
        <button disabled={page === 1} onClick={() => onPage(page - 1)} className="rounded-lg border px-3 py-2 disabled:opacity-40">
          {isDe ? "Zurück" : "Previous"}
        </button>
        <button disabled={page === pages} onClick={() => onPage(page + 1)} className="rounded-lg border px-3 py-2 disabled:opacity-40">
          {isDe ? "Weiter" : "Next"}
        </button>
      </div>
    </div>
  );
}

function Status({ value, isDe }: { value: string; isDe?: boolean }) {
  const normalized = value.toLowerCase();
  const tone =
    normalized === "done" || normalized === "completed" || normalized === "parsed"
      ? "bg-emerald-500/12 text-emerald-700 ring-emerald-600/20 dark:text-emerald-300"
      : normalized === "failed"
        ? "bg-destructive/10 text-destructive ring-destructive/20"
        : "bg-amber-500/10 text-amber-700 ring-amber-600/20 dark:text-amber-300";

  let displayLabel = value.replaceAll("_", " ");
  if (isDe) {
    if (normalized === "done" || normalized === "completed") displayLabel = "Abgeschlossen";
    else if (normalized === "parsed") displayLabel = "Geparst";
    else if (normalized === "failed") displayLabel = "Fehlgeschlagen";
    else if (normalized === "pending") displayLabel = "Ausstehend";
    else if (normalized === "processing") displayLabel = "In Bearbeitung";
  }

  return (
    <span className={cn("inline-flex rounded-full px-2.5 py-1 text-xs font-semibold capitalize ring-1", tone)}>
      {displayLabel}
    </span>
  );
}
function score(value: number | null | undefined) { return typeof value === "number" ? (Number.isInteger(value) ? String(value) : value.toFixed(1)) : "—"; }
