"use client";

import { useMemo, useState } from "react";
import { useParams } from "next/navigation";
import { Calendar, Plus, Search, Settings, Trash2 } from "lucide-react";
import Link from "next/link";

import { deleteProject } from "@/api/projects";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { AppSelect } from "@/components/ui/app-select";
import { useProjects } from "@/hooks/use-project-data";
import { cn } from "@/lib/utils";

/* ---------- Status badge styling ---------- */
const STATUS_STYLES: Record<string, { badge: string; dot: string; label: { de: string; en: string } }> = {
  active: {
    badge: "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border-emerald-500/25",
    dot: "bg-emerald-500",
    label: { de: "Aktiv", en: "Active" },
  },
  inactive: {
    badge: "bg-amber-500/10 text-amber-700 dark:text-amber-400 border-amber-500/25",
    dot: "bg-amber-500",
    label: { de: "Inaktiv", en: "Inactive" },
  },
  archived: {
    badge: "bg-muted text-muted-foreground border-border/60",
    dot: "bg-muted-foreground/60",
    label: { de: "Archiviert", en: "Archived" },
  },
};

function StatusBadge({ status, locale }: { status: string; locale: string }) {
  const isDe = locale === "de";
  const s = STATUS_STYLES[status] ?? STATUS_STYLES.archived;
  return (
    <span className={cn("inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold select-none", s.badge)}>
      <span className={cn("size-1.5 rounded-full", s.dot)} />
      {isDe ? s.label.de : s.label.en}
    </span>
  );
}

/* ---------- Custom dropdown for status filter ---------- */
const FILTER_OPTIONS = [
  { value: "all", labelDe: "Alle Status", labelEn: "All statuses" },
  { value: "active", labelDe: "Aktiv", labelEn: "Active" },
  { value: "inactive", labelDe: "Inaktiv", labelEn: "Inactive" },
  { value: "archived", labelDe: "Archiviert", labelEn: "Archived" },
];

function StatusFilterDropdown({
  value,
  onChange,
  locale,
}: {
  value: string;
  onChange: (v: string) => void;
  locale: string;
}) {
  const isDe = locale === "de";
  return <AppSelect value={value} onValueChange={onChange} className="min-w-[160px]" options={FILTER_OPTIONS.map((option) => ({ value: option.value, label: isDe ? option.labelDe : option.labelEn, icon: option.value === "all" ? undefined : <span className={cn("size-2 shrink-0 rounded-full", STATUS_STYLES[option.value]?.dot ?? "bg-muted-foreground")} /> }))} />;
}

export default function ProjectsPage() {
  const { locale } = useParams<{ locale: string }>();
  const isDe = locale === "de";
  const projects = useProjects();
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("all");
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const filtered = useMemo(
    () =>
      (projects.data || []).filter(
        (project) =>
          (status === "all" || project.status === status) &&
          `${project.name} ${project.domain}`.toLowerCase().includes(query.toLowerCase()),
      ),
    [projects.data, query, status],
  );

  const handleDelete = async (projectId: string, projectName: string) => {
    const confirmMsg = isDe
      ? `Möchten Sie das Projekt "${projectName}" wirklich unwiderruflich löschen?`
      : `Are you sure you want to permanently delete "${projectName}"?`;
    if (!window.confirm(confirmMsg)) return;

    setDeletingId(projectId);
    try {
      await deleteProject(projectId);
      await projects.reload();
    } catch (err) {
      console.error("Failed to delete project", err);
    } finally {
      setDeletingId(null);
    }
  };

  if (projects.isLoading || projects.error) {
    return <ResourceState loading={projects.isLoading} error={projects.error} onRetry={projects.reload} />;
  }

  return (
    <div className="space-y-7 pb-12">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-primary">{isDe ? "Portfolio" : "Portfolio"}</p>
          <h1 className="mt-1 text-3xl font-semibold text-foreground">
            {isDe ? "Projekte" : "Projects"}
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            {isDe
              ? "Für die Content-Analyse und GEO-Optimierung konfigurierte Hochschul-Websites."
              : "University websites configured for content intelligence and GEO optimization."}
          </p>
        </div>
        <Link
          href={`/${locale}/projects/new`}
          className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground hover:opacity-90 shadow-sm transition"
        >
          <Plus size={16} />
          <span>{isDe ? "Neues Projekt anlegen" : "New project"}</span>
        </Link>
      </header>

      <section className="flex flex-wrap gap-3">
        <label className="relative min-w-64 flex-1">
          <Search className="absolute left-3.5 top-3.5 text-muted-foreground" size={16} />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder={isDe ? "Projekte oder Domains durchsuchen…" : "Search projects or domains…"}
            className="w-full rounded-xl border bg-background pl-10 pr-4 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20 transition"
          />
        </label>
        <StatusFilterDropdown value={status} onChange={setStatus} locale={locale} />
      </section>

      {filtered.length ? (
        <section className="grid gap-4 lg:grid-cols-2">
          {filtered.map((project) => (
            <article key={project.id} className="rounded-3xl border bg-card p-6 shadow-sm flex flex-col justify-between space-y-4 transition hover:border-primary/30 hover:shadow-md">
              <div className="space-y-4">
                <div className="flex items-start justify-between gap-4">
                  <div className="min-w-0 flex-1 space-y-0.5">
                    <h2 className="text-lg sm:text-xl font-semibold text-foreground tracking-tight truncate">
                      {project.name}
                    </h2>
                    <p className="text-xs sm:text-sm font-mono text-muted-foreground truncate">
                      {project.domain}
                    </p>
                  </div>

                  <div className="flex items-center gap-1.5 shrink-0">
                    <StatusBadge status={project.status} locale={locale} />
                    <button
                      type="button"
                      title={isDe ? "Projekt löschen" : "Delete project"}
                      disabled={deletingId === project.id}
                      onClick={() => void handleDelete(project.id, project.name)}
                      className="rounded-xl p-1.5 text-muted-foreground/60 hover:bg-destructive/10 hover:text-destructive transition cursor-pointer"
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3 rounded-2xl bg-muted/50 p-4 text-sm">
                  <div>
                    <p className="text-xs text-muted-foreground">{isDe ? "Crawl Scope" : "Crawl scope"}</p>
                    <p className="mt-1 font-medium text-foreground">
                      {project.max_urls} URLs · depth {project.max_depth}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground">{isDe ? "Letzter Scan" : "Last scan"}</p>
                    <p className="mt-1 font-medium text-foreground">
                      {formatTimestamp(project.last_scan_at, locale)}
                    </p>
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between gap-4 border-t pt-4">
                <div className="flex min-w-0 items-center gap-3 text-xs text-muted-foreground">
                  <span className="inline-flex items-center gap-1.5 whitespace-nowrap"><Calendar size={13} />{formatTimestamp(project.created_at, locale)}</span>
                  <Link
                    className="inline-flex items-center gap-1 font-semibold transition hover:text-foreground"
                    href={`/${locale}/projects/${project.id}/settings`}
                  >
                    <Settings size={14} />
                    <span>{isDe ? "Einstellungen" : "Settings"}</span>
                  </Link>
                </div>

                <Link
                  className="inline-flex items-center text-sm font-semibold text-primary hover:underline"
                  href={`/${locale}/projects/${project.id}/overview`}
                >
                  {isDe ? "Workspace öffnen →" : "Open workspace →"}
                </Link>
              </div>
            </article>
          ))}
        </section>
      ) : (
        <ResourceState loading={false} error={null} empty />
      )}
    </div>
  );
}
