"use client";

import { startTransition, useEffect, useMemo, useRef, useState } from "react";
import {
  BarChart3,
  Check,
  ChevronsUpDown,
  FileText,
  FileSearch,
  FolderKanban,
  Globe2,
  History,
  LogOut,
  Moon,
  Plus,
  Scale,
  Search,
  Settings,
  Sun,
  UserCircle,
  Wrench,
  X,
} from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useTheme } from "next-themes";

import type { Project } from "@/api/types";
import { useProjects } from "@/hooks/use-project-data";
import { logout } from "@/lib/auth";
import { cn } from "@/lib/utils";

const SELECTED_PROJECT_KEY = "geolyse.selectedProjectId";
type WorkspaceSegment = "overview" | "research" | "recommendations" | "reports" | "history" | "settings";

export default function Sidebar({ locale }: { locale: string }) {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const accountTranslations = useTranslations("account");
  const projects = useProjects();
  const [mounted, setMounted] = useState(false);
  const [rememberedProjectId, setRememberedProjectId] = useState<string | null>(null);
  const [pendingSegment, setPendingSegment] = useState<WorkspaceSegment | null>(null);
  const [projectPickerOpen, setProjectPickerOpen] = useState(false);
  const routeProjectCandidate = pathname.match(/\/projects\/([^/]+)/)?.[1] ?? null;
  const routeProjectId = routeProjectCandidate === "new" ? null : routeProjectCandidate;
  const de = locale === "de";
  const labels = de
    ? { dashboard: "Übersicht", projects: "Projekte", benchmarks: "Benchmarks", workspace: "Projektbereich", overview: "Projekt-Dashboard", research: "Recherche", recommendations: "Empfehlungen", history: "Analyseverlauf", settings: "Einstellungen", logout: "Abmelden", theme: "Darstellung", selectProject: "Projekt auswählen", chooseProject: "Projekt für {target} auswählen", noProjects: "Noch keine Projekte verfügbar", cancel: "Abbrechen", searchProjects: "Projekte oder Domains suchen", viewAllProjects: "Alle Projekte", newProject: "Neues Projekt", noMatches: "Keine passenden Projekte", active: "Aktiv", inactive: "Inaktiv", archived: "Archiviert" }
    : { dashboard: "Dashboard", projects: "Projects", benchmarks: "Benchmarks", workspace: "Project workspace", overview: "Project dashboard", research: "Research", recommendations: "Recommendations", history: "Analysis history", settings: "Settings", logout: "Sign out", theme: "Appearance", selectProject: "Select project", chooseProject: "Select a project for {target}", noProjects: "No projects are available yet", cancel: "Cancel", searchProjects: "Search projects or domains", viewAllProjects: "View all projects", newProject: "New project", noMatches: "No matching projects", active: "Active", inactive: "Inactive", archived: "Archived" };


  useEffect(() => {
    setMounted(true);
    const stored = window.localStorage.getItem(SELECTED_PROJECT_KEY);
    if (stored) setRememberedProjectId(stored);
  }, []);

  useEffect(() => {
    if (!routeProjectId) return;
    window.localStorage.setItem(SELECTED_PROJECT_KEY, routeProjectId);
    setRememberedProjectId(routeProjectId);
  }, [routeProjectId]);

  useEffect(() => {
    if (!projects.data || !rememberedProjectId) return;
    if (projects.data.some((project) => project.id === rememberedProjectId)) return;
    window.localStorage.removeItem(SELECTED_PROJECT_KEY);
    setRememberedProjectId(null);
  }, [projects.data, rememberedProjectId]);

  const selectedProjectId = routeProjectId ?? rememberedProjectId;
  const selectedProject = useMemo(
    () => projects.data?.find((project) => project.id === selectedProjectId) ?? null,
    [projects.data, selectedProjectId],
  );
  const workspace: Array<{ segment: WorkspaceSegment; label: string; icon: typeof Globe2 }> = [
    { segment: "overview", label: labels.overview, icon: Globe2 },
    { segment: "research", label: labels.research, icon: FileSearch },
    { segment: "recommendations", label: labels.recommendations, icon: Wrench },
    { segment: "reports", label: de ? "Formelle Berichte" : "Formal reports", icon: FileText },
    { segment: "history", label: labels.history, icon: History },
    { segment: "settings", label: labels.settings, icon: Settings },
  ];

  function goToWorkspace(segment: WorkspaceSegment) {
    if (!selectedProjectId) {
      setPendingSegment(segment);
      return;
    }
    router.push(`/${locale}/projects/${selectedProjectId}/${segment}`);
  }

  function selectProject(projectId: string, destination: WorkspaceSegment = "overview") {
    window.localStorage.setItem(SELECTED_PROJECT_KEY, projectId);
    setRememberedProjectId(projectId);
    setPendingSegment(null);
    router.push(`/${locale}/projects/${projectId}/${destination}`);
  }

  const currentSegment = workspace.find((item) =>
    pathname === `/${locale}/projects/${routeProjectId}/${item.segment}` ||
    (item.segment === "research" && pathname.startsWith(`/${locale}/projects/${routeProjectId}/research/`)),
  )?.segment ?? "overview";

  async function signOut() {
    await logout();
    router.replace(`/${locale}/auth/login`);
  }

  return (
    <aside className="flex h-full w-72 shrink-0 flex-col border-r border-sidebar-border bg-sidebar px-4 py-5">
      <Link href={`/${locale}/dashboard`} className="flex items-center gap-3 rounded-2xl px-2 py-2">
        <span className="flex h-11 w-24 shrink-0 items-center justify-center rounded-xl bg-white px-2 shadow-sm">
          <Image src="/brand/thws-logo.png" alt="Technische Hochschule Würzburg-Schweinfurt" width={270} height={112} priority className="h-auto w-full" />
        </span>
        <span><span className="block text-base font-semibold tracking-tight text-sidebar-foreground">GEOlyse</span><span className="block text-xs text-sidebar-foreground/60">University intelligence</span></span>
      </Link>

      <nav className="sidebar-nav mt-8 flex-1 space-y-1 overflow-y-auto">
        <p className="px-3 pb-2 text-[11px] font-semibold uppercase tracking-[0.16em] text-sidebar-foreground/55">Workspace</p>
        <SidebarLink href={`/${locale}/dashboard`} label={labels.dashboard} icon={BarChart3} active={pathname === `/${locale}/dashboard`} />
        <SidebarLink href={`/${locale}/projects`} label={labels.projects} icon={FolderKanban} active={pathname === `/${locale}/projects` || pathname === `/${locale}/projects/new`} />
        <SidebarLink href={`/${locale}/benchmarks`} label={labels.benchmarks} icon={Scale} active={pathname.startsWith(`/${locale}/benchmarks`)} />

        <p className="mt-7 px-3 pb-2 text-[11px] font-semibold uppercase tracking-[0.16em] text-sidebar-foreground/55">{labels.workspace}</p>
        <ProjectSwitcher
          locale={locale}
          projects={projects.data ?? []}
          loading={projects.isLoading}
          selectedProjectId={selectedProjectId}
          selectedProject={selectedProject}
          labels={labels}
          open={projectPickerOpen}
          onOpenChange={setProjectPickerOpen}
          onSelect={(project) => selectProject(project.id, currentSegment)}
        />
        {workspace.map((item) => <WorkspaceLink key={item.segment} label={item.label} icon={item.icon} active={pathname === `/${locale}/projects/${selectedProjectId}/${item.segment}` || (item.segment === "research" && pathname.startsWith(`/${locale}/projects/${selectedProjectId}/research/`))} onClick={() => goToWorkspace(item.segment)} />)}
      </nav>

      <div className="space-y-3 border-t border-sidebar-border pt-4">
        <SidebarLink
          href={`/${locale}/account`}
          label={accountTranslations("navigation_label")}
          icon={UserCircle}
          active={pathname === `/${locale}/account`}
        />
        <div className="flex items-center gap-2"><button type="button" aria-label={labels.theme} onClick={() => setTheme(theme === "dark" ? "light" : "dark")} className="flex size-10 items-center justify-center rounded-xl bg-sidebar-accent text-sidebar-foreground/70 hover:text-primary">{mounted && theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}</button><div className="flex flex-1 rounded-xl bg-sidebar-accent p-1 text-xs"><Language locale={locale} pathname={pathname} targetLocale="de">DE</Language><Language locale={locale} pathname={pathname} targetLocale="en">EN</Language></div><button type="button" aria-label={labels.logout} onClick={() => void signOut()} className="flex size-10 items-center justify-center rounded-xl text-sidebar-foreground/65 hover:bg-destructive/10 hover:text-destructive"><LogOut size={17} /></button></div>
      </div>

      {pendingSegment ? <ProjectPickerDialog projects={projects.data ?? []} loading={projects.isLoading} target={workspace.find((item) => item.segment === pendingSegment)?.label ?? pendingSegment} labels={labels} onCancel={() => setPendingSegment(null)} onSelect={(project) => selectProject(project.id, pendingSegment)} /> : null}
      {selectedProject ? <span className="sr-only">{selectedProject.name}</span> : null}
    </aside>
  );
}

type ProjectSwitcherLabels = {
  projects: string;
  selectProject: string;
  noProjects: string;
  searchProjects: string;
  viewAllProjects: string;
  newProject: string;
  noMatches: string;
  active: string;
  inactive: string;
  archived: string;
};

function ProjectSwitcher({ locale, projects, loading, selectedProjectId, selectedProject, labels, open, onOpenChange, onSelect }: {
  locale: string;
  projects: Project[];
  loading: boolean;
  selectedProjectId: string | null;
  selectedProject: Project | null;
  labels: ProjectSwitcherLabels;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSelect: (project: Project) => void;
}) {
  const [query, setQuery] = useState("");
  const searchRef = useRef<HTMLInputElement>(null);
  const filtered = useMemo(() => {
    const normalized = query.trim().toLocaleLowerCase();
    if (!normalized) return projects;
    return projects.filter((project) =>
      `${project.name} ${project.domain} ${project.keywords?.join(" ") || ""}`
        .toLocaleLowerCase()
        .includes(normalized),
    );
  }, [projects, query]);

  useEffect(() => {
    if (!open) {
      setQuery("");
      return;
    }
    const timer = window.setTimeout(() => searchRef.current?.focus(), 50);
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") onOpenChange(false);
    }
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [onOpenChange, open]);

  function choose(project: Project) {
    onOpenChange(false);
    onSelect(project);
  }

  return (
    <div className="relative px-1">
      {/* Sidebar Trigger Button */}
      <button
        type="button"
        aria-haspopup="dialog"
        aria-expanded={open}
        onClick={() => onOpenChange(true)}
        className={cn(
          "flex h-14 w-full items-center gap-3 rounded-2xl border border-sidebar-border bg-sidebar-accent/70 px-3.5 py-2 text-left text-sidebar-foreground shadow-sm transition-all hover:border-primary/60 hover:bg-sidebar-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary cursor-pointer group",
          open && "border-primary ring-2 ring-primary/20 bg-sidebar-accent",
        )}
      >
        <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-primary/15 text-primary transition-transform group-hover:scale-105">
          <FolderKanban size={17} />
        </span>
        <span className="min-w-0 flex-1">
          <span className="block truncate text-xs font-bold leading-tight text-sidebar-foreground">
            {selectedProject?.name ?? labels.selectProject}
          </span>
          {selectedProject ? (
            <span className="mt-0.5 block truncate text-[11px] text-sidebar-foreground/60">
              {selectedProject.domain}
            </span>
          ) : null}
        </span>
        <ChevronsUpDown size={16} className="shrink-0 text-sidebar-foreground/60 transition-colors group-hover:text-sidebar-foreground" />
      </button>

      {/* Centered Pop-up Modal Dialog */}
      {open ? (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={labels.selectProject}
          className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-md p-4 animate-in fade-in-0 duration-200"
          onClick={(e) => {
            if (e.target === e.currentTarget) onOpenChange(false);
          }}
        >
          <div className="w-full max-w-xl overflow-hidden rounded-3xl border border-border bg-card shadow-2xl animate-in zoom-in-95 duration-200">
            {/* Search Header */}
            <div className="flex items-center gap-3 border-b border-border/80 px-5 py-4 bg-muted/20">
              <Search className="size-5 shrink-0 text-primary" />
              <input
                ref={searchRef}
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder={labels.searchProjects}
                className="h-10 flex-1 bg-transparent text-base font-medium text-foreground placeholder:text-muted-foreground focus:outline-none"
              />
              {query ? (
                <button
                  type="button"
                  onClick={() => setQuery("")}
                  className="rounded-lg p-1 text-xs text-muted-foreground hover:bg-muted hover:text-foreground"
                >
                  Clear
                </button>
              ) : null}
              <button
                type="button"
                aria-label="Close project selector"
                onClick={() => onOpenChange(false)}
                className="inline-flex size-9 shrink-0 items-center justify-center rounded-xl border border-border bg-background text-muted-foreground transition-colors hover:border-primary/40 hover:text-foreground"
              >
                <X size={17} />
              </button>
            </div>

            {/* Modal Body: Project Cards */}
            <div className="max-h-[min(60vh,30rem)] overflow-y-auto p-4 space-y-2.5">
              <p className="px-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-muted-foreground">
                {labels.projects} ({filtered.length})
              </p>

              {loading ? (
                <p className="py-10 text-center text-sm text-muted-foreground">Loading projects…</p>
              ) : !projects.length ? (
                <p className="py-10 text-center text-sm text-muted-foreground">{labels.noProjects}</p>
              ) : !filtered.length ? (
                <div className="py-10 text-center">
                  <p className="text-sm font-semibold text-foreground">{labels.noMatches}</p>
                  <p className="mt-1 text-xs text-muted-foreground">Try searching with a different term</p>
                </div>
              ) : (
                filtered.map((project) => {
                  const isSelected = project.id === selectedProjectId;
                  return (
                    <button
                      key={project.id}
                      type="button"
                      onClick={() => choose(project)}
                      className={cn(
                        "flex w-full items-center gap-4 rounded-2xl border p-4 text-left transition-all cursor-pointer group",
                        isSelected
                          ? "border-primary/60 bg-primary/[0.07] ring-1 ring-primary/30 shadow-xs"
                          : "border-border/60 bg-card hover:border-primary/40 hover:bg-muted/50 hover:shadow-xs",
                      )}
                    >
                      <span
                        className={cn(
                          "flex size-11 shrink-0 items-center justify-center rounded-2xl transition-transform group-hover:scale-105",
                          project.status === "active"
                            ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400"
                            : "bg-muted text-muted-foreground",
                        )}
                      >
                        <Globe2 size={22} />
                      </span>
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-2">
                          <h3 className="text-base font-semibold text-foreground group-hover:text-primary transition-colors">
                            {project.name}
                          </h3>
                        </div>
                        <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                          <span className="font-medium text-foreground/80">{project.domain}</span>
                          <span className="size-1 rounded-full bg-muted-foreground/30" />
                          <span>
                            {project.max_urls} URLs · depth {project.max_depth}
                          </span>
                          <span className="size-1 rounded-full bg-muted-foreground/30" />
                          <span
                            className={cn(
                              "inline-flex items-center gap-1 font-semibold",
                              project.status === "active"
                                ? "text-emerald-600 dark:text-emerald-400"
                                : "text-muted-foreground",
                            )}
                          >
                            <span
                              className={cn(
                                "size-1.5 rounded-full",
                                project.status === "active" ? "bg-emerald-500" : "bg-muted-foreground",
                              )}
                            />
                            {labels[project.status]}
                          </span>
                        </div>
                      </div>
                      {isSelected ? (
                        <span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-xs">
                          <Check size={15} strokeWidth={2.5} />
                        </span>
                      ) : null}
                    </button>
                  );
                })
              )}
            </div>

            {/* Modal Footer */}
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border bg-muted/30 px-5 py-3.5">
              <Link
                onClick={() => onOpenChange(false)}
                href={`/${locale}/projects`}
                className="inline-flex items-center gap-2 rounded-xl border border-border bg-background px-3.5 py-2 text-xs font-semibold text-foreground shadow-xs transition hover:bg-muted cursor-pointer"
              >
                <FolderKanban size={15} className="text-muted-foreground" />
                {labels.viewAllProjects}
              </Link>
              <Link
                onClick={() => onOpenChange(false)}
                href={`/${locale}/projects/new`}
                className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow-sm transition hover:bg-primary/90 cursor-pointer"
              >
                <Plus size={15} />
                {labels.newProject}
              </Link>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}

function SidebarLink({ href, label, icon: Icon, active }: { href: string; label: string; icon: typeof Globe2; active: boolean }) { return <Link href={href} className={cn("flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors", active ? "bg-primary text-primary-foreground shadow-sm" : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground")}><Icon size={17} />{label}</Link>; }
function WorkspaceLink({ label, icon: Icon, active, onClick }: { label: string; icon: typeof Globe2; active: boolean; onClick: () => void }) { return <button type="button" onClick={onClick} className={cn("flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-medium transition-colors", active ? "bg-primary text-primary-foreground shadow-sm" : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground")}><Icon size={17} />{label}</button>; }
function ProjectPickerDialog({ projects, loading, target, labels, onCancel, onSelect }: { projects: Project[]; loading: boolean; target: string; labels: { chooseProject: string; noProjects: string; cancel: string }; onCancel: () => void; onSelect: (project: Project) => void }) { return <div role="dialog" aria-modal="true" aria-label={labels.chooseProject.replace("{target}", target)} className="absolute inset-0 z-50 flex items-center justify-center bg-background/80 p-4 backdrop-blur-sm"><div className="w-full rounded-2xl border bg-card p-5 shadow-xl"><h2 className="text-base font-semibold">{labels.chooseProject.replace("{target}", target)}</h2><div className="mt-4 max-h-64 space-y-2 overflow-y-auto">{loading ? <p className="text-sm text-muted-foreground">…</p> : projects.length ? projects.map((project) => <button key={project.id} type="button" onClick={() => onSelect(project)} className="block w-full rounded-xl border px-3 py-3 text-left hover:border-primary hover:bg-primary/5"><span className="block text-sm font-medium">{project.name}</span><span className="mt-1 block truncate text-xs text-muted-foreground">{project.domain}</span></button>) : <p className="text-sm text-muted-foreground">{labels.noProjects}</p>}</div><button type="button" onClick={onCancel} className="mt-4 text-sm font-medium text-muted-foreground hover:text-foreground">{labels.cancel}</button></div></div>; }
function Language({ locale, pathname, targetLocale, children }: { locale: string; pathname: string; targetLocale: string; children: React.ReactNode }) {
  const router = useRouter();
  const active = locale === targetLocale;
  const [pending, setPending] = useState(false);
  const href = pathname.replace(`/${locale}`, `/${targetLocale}`);
  function changeLanguage() {
    if (active || pending) return;
    setPending(true);
    router.prefetch(href);
    startTransition(() => router.replace(href, { scroll: false }));
  }
  return <button type="button" aria-current={active ? "page" : undefined} aria-label={`Switch to ${targetLocale}`} onClick={changeLanguage} className={cn("flex-1 rounded-lg px-2 py-1.5 text-center font-semibold transition-all duration-200", active ? "bg-card text-foreground shadow-sm" : "text-sidebar-foreground/65 hover:text-sidebar-foreground", pending && "animate-pulse")}>{children}</button>;
}
