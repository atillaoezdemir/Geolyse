"use client";

import { useEffect, useMemo, useRef, useState, useTransition } from "react";
import { createPortal } from "react-dom";
import {
  BarChart3,
  Check,
  ChevronsUpDown,
  FileText,
  FileSearch,
  FolderKanban,
  Globe2,
  HelpCircle,
  History,
  LogOut,
  Moon,
  PanelLeftClose,
  Pin,
  Plus,
  Scale,
  Search,
  Settings,
  Sun,
  Trash2,
  Wrench,
  X,
} from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useTheme } from "next-themes";

import { deleteProject } from "@/api/projects";
import type { Project } from "@/api/types";
import { useProjects } from "@/hooks/use-project-data";
import { useProfile } from "@/hooks/use-profile";
import { logout } from "@/lib/auth";
import { cn } from "@/lib/utils";

const SELECTED_PROJECT_KEY = "geolyse.selectedProjectId";
const SIDEBAR_PINNED_KEY = "geolyse.sidebar_pinned";
type WorkspaceSegment = "overview" | "research" | "recommendations" | "reports" | "history" | "settings";

let cachedProjectId: string | null = null;
let cachedProjectData: Project | null = null;
let cachedPinned: boolean | null = null;
let cachedFullName: string | null = null;

const getInitialProjectId = (): string | null => {
  if (cachedProjectId) return cachedProjectId;
  if (typeof window !== "undefined") {
    const stored = window.localStorage.getItem(SELECTED_PROJECT_KEY);
    if (stored) {
      cachedProjectId = stored;
      return stored;
    }
  }
  return null;
};

const getInitialPinned = (): boolean => {
  if (cachedPinned !== null) return cachedPinned;
  if (typeof window !== "undefined") {
    const saved = window.localStorage.getItem(SIDEBAR_PINNED_KEY);
    if (saved !== null) {
      const val = saved === "true";
      cachedPinned = val;
      return val;
    }
  }
  return true;
};

const getInitialFullName = (): string => {
  if (cachedFullName !== null) return cachedFullName;
  if (typeof window !== "undefined") {
    const fn = window.localStorage.getItem("geolyse.admin_first_name") || "";
    const ln = window.localStorage.getItem("geolyse.admin_last_name") || "";
    const full = `${fn} ${ln}`.trim();
    cachedFullName = full;
    return full;
  }
  return "";
};

export default function Sidebar({ locale }: { locale: string }) {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const accountTranslations = useTranslations("account");
  const profile = useProfile();
  const reloadProfile = profile.reload;
  const projects = useProjects();
  const [mounted, setMounted] = useState(() => typeof window !== "undefined");
  const [isPinned, setIsPinned] = useState<boolean>(getInitialPinned);
  const [isHovered, setIsHovered] = useState(false);
  const [hasFocusWithin, setHasFocusWithin] = useState(false);
  const hoverTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const [rememberedProjectId, setRememberedProjectId] = useState<string | null>(getInitialProjectId);
  const [pendingSegment, setPendingSegment] = useState<WorkspaceSegment | null>(null);
  const [projectPickerOpen, setProjectPickerOpen] = useState(false);
  const routeProjectCandidate = pathname.match(/\/projects\/([^/]+)/)?.[1] ?? null;
  const routeProjectId = routeProjectCandidate === "new" ? null : routeProjectCandidate;
  const de = locale === "de";
  const labels = de
    ? { dashboard: "Übersicht", projects: "Projekte", benchmarks: "Benchmarks", help: "Hilfe & Anleitung", workspace: "Projektbereich", overview: "Projekt-Dashboard", research: "Recherche", recommendations: "Empfehlungen", history: "Analyseverlauf", settings: "Einstellungen", logout: "Abmelden", theme: "Darstellung", selectProject: "Projekt auswählen", noProjects: "Noch keine Projekte verfügbar", searchProjects: "Projekte oder Domains suchen", viewAllProjects: "Alle Projekte", newProject: "Neues Projekt", noMatches: "Keine passenden Projekte", active: "Aktiv", inactive: "Inaktiv", archived: "Archiviert", clearSearch: "Leeren", closeProjectSelector: "Projektauswahl schließen", loadingProjects: "Projekte werden geladen…", searchHint: "Versuchen Sie es mit einem anderen Suchbegriff", deleteProject: "Projekt löschen" }
    : { dashboard: "Dashboard", projects: "Projects", benchmarks: "Benchmarks", help: "Help & Guide", workspace: "Project workspace", overview: "Project dashboard", research: "Research", recommendations: "Recommendations", history: "Analysis history", settings: "Settings", logout: "Sign out", theme: "Appearance", selectProject: "Select project", noProjects: "No projects are available yet", searchProjects: "Search projects or domains", viewAllProjects: "View all projects", newProject: "New project", noMatches: "No matching projects", active: "Active", inactive: "Inactive", archived: "Archived", clearSearch: "Clear", closeProjectSelector: "Close project selector", loadingProjects: "Loading projects…", searchHint: "Try searching with a different term", deleteProject: "Delete project" };

  const [fullName, setFullName] = useState<string>(getInitialFullName);

  useEffect(() => {
    setMounted(true);
    const stored = window.localStorage.getItem(SELECTED_PROJECT_KEY);
    if (stored) {
      cachedProjectId = stored;
      setRememberedProjectId(stored);
    }
    const savedPinned = window.localStorage.getItem(SIDEBAR_PINNED_KEY);
    if (savedPinned !== null) {
      const val = savedPinned === "true";
      cachedPinned = val;
      setIsPinned(val);
    }
  }, []);

  const togglePin = () => {
    setIsPinned((prev) => {
      const next = !prev;
      cachedPinned = next;
      window.localStorage.setItem(SIDEBAR_PINNED_KEY, String(next));
      return next;
    });
  };

  const handleToggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.cookie = `geolyse_theme=${next}; path=/; max-age=31536000; SameSite=Lax`;
    document.cookie = `theme=${next}; path=/; max-age=31536000; SameSite=Lax`;
    if (next === "dark") {
      document.documentElement.classList.add("dark");
      document.documentElement.style.colorScheme = "dark";
      document.documentElement.style.backgroundColor = "#101820";
    } else {
      document.documentElement.classList.remove("dark");
      document.documentElement.style.colorScheme = "light";
      document.documentElement.style.backgroundColor = "#f3f6f9";
    }
  };

  const handleMouseEnter = () => {
    if (hoverTimeoutRef.current) {
      clearTimeout(hoverTimeoutRef.current);
      hoverTimeoutRef.current = null;
    }
    setIsHovered(true);
  };

  const handleMouseLeave = () => {
    if (hoverTimeoutRef.current) clearTimeout(hoverTimeoutRef.current);
    hoverTimeoutRef.current = setTimeout(() => {
      setIsHovered(false);
    }, 220);
  };

  useEffect(() => {
    const loadProfileName = () => {
      const fn = window.localStorage.getItem("geolyse.admin_first_name") || "";
      const ln = window.localStorage.getItem("geolyse.admin_last_name") || "";
      const full = `${fn} ${ln}`.trim();
      cachedFullName = full;
      setFullName(full);
    };
    loadProfileName();
    const refreshProfile = () => {
      void reloadProfile();
      loadProfileName();
    };
    window.addEventListener("geolyse:profile-updated", refreshProfile);
    return () => window.removeEventListener("geolyse:profile-updated", refreshProfile);
  }, [reloadProfile]);

  useEffect(() => {
    if (!routeProjectId) return;
    cachedProjectId = routeProjectId;
    window.localStorage.setItem(SELECTED_PROJECT_KEY, routeProjectId);
    setRememberedProjectId(routeProjectId);
  }, [routeProjectId]);

  useEffect(() => {
    if (!projects.data || projects.isLoading || projects.data.length === 0 || !rememberedProjectId) return;
    if (projects.data.some((project) => project.id === rememberedProjectId)) return;
    cachedProjectId = null;
    cachedProjectData = null;
    window.localStorage.removeItem(SELECTED_PROJECT_KEY);
    setRememberedProjectId(null);
  }, [projects.data, projects.isLoading, rememberedProjectId]);

  const selectedProjectId = routeProjectId ?? rememberedProjectId;
  const selectedProject = useMemo(() => {
    if (!selectedProjectId) return null;
    const found = projects.data?.find((project) => project.id === selectedProjectId);
    if (found) return found;
    if (cachedProjectData && cachedProjectData.id === selectedProjectId) {
      return cachedProjectData;
    }
    return null;
  }, [projects.data, selectedProjectId]);

  useEffect(() => {
    if (selectedProject) {
      cachedProjectData = selectedProject;
    }
  }, [selectedProject]);

  const dbFullName = [profile.data?.first_name, profile.data?.last_name].filter(Boolean).join(" ").trim();
  const effectiveFullName = dbFullName || fullName;
  const profileDisplayName = effectiveFullName || profile.data?.username || accountTranslations("navigation_label");
  const profileSubtitle = effectiveFullName
    ? `@${profile.data?.username || "admin"}`
    : accountTranslations("navigation_label");
  const workspace: Array<{ segment: WorkspaceSegment; label: string; icon: typeof Globe2 }> = [
    { segment: "overview", label: labels.overview, icon: Globe2 },
    { segment: "research", label: labels.research, icon: FileSearch },
    { segment: "recommendations", label: labels.recommendations, icon: Wrench },
    { segment: "reports", label: de ? "Formelle Berichte" : "Formal reports", icon: FileText },
    { segment: "history", label: labels.history, icon: History },
    { segment: "settings", label: labels.settings, icon: Settings },
  ];

  const currentSegment = workspace.find((item) =>
    pathname === `/${locale}/projects/${routeProjectId}/${item.segment}` ||
    (item.segment === "research" && pathname.startsWith(`/${locale}/projects/${routeProjectId}/research/`)),
  )?.segment ?? "overview";

  useEffect(() => {
    return () => {
      if (hoverTimeoutRef.current) {
        clearTimeout(hoverTimeoutRef.current);
      }
    };
  }, []);

  const isProjectDialogOpen = projectPickerOpen || pendingSegment !== null;
  const dialogDestination = pendingSegment ?? currentSegment;
  const isExpanded = isPinned || isHovered || hasFocusWithin || isProjectDialogOpen;

  const handleFocusCapture = () => {
    if (hoverTimeoutRef.current) {
      clearTimeout(hoverTimeoutRef.current);
      hoverTimeoutRef.current = null;
    }
    setHasFocusWithin(true);
  };

  const handleBlurCapture = (event: React.FocusEvent<HTMLDivElement>) => {
    if (event.currentTarget.contains(event.relatedTarget as Node | null)) return;
    setHasFocusWithin(false);
  };

  const handleOpenProjectPicker = () => {
    if (hoverTimeoutRef.current) {
      clearTimeout(hoverTimeoutRef.current);
      hoverTimeoutRef.current = null;
    }
    setIsHovered(false);
    setProjectPickerOpen(true);
  };

  const handleCloseProjectDialog = () => {
    if (hoverTimeoutRef.current) {
      clearTimeout(hoverTimeoutRef.current);
      hoverTimeoutRef.current = null;
    }
    setProjectPickerOpen(false);
    setPendingSegment(null);
    setIsHovered(false);
  };

  const handleSelectProjectFromDialog = (project: Project) => {
    const dest = dialogDestination;
    handleCloseProjectDialog();
    selectProject(project.id, dest);
  };

  function goToWorkspace(segment: WorkspaceSegment) {
    if (!selectedProjectId) {
      if (hoverTimeoutRef.current) {
        clearTimeout(hoverTimeoutRef.current);
        hoverTimeoutRef.current = null;
      }
      setIsHovered(false);
      setPendingSegment(segment);
      return;
    }
    router.push(`/${locale}/projects/${selectedProjectId}/${segment}`);
  }

  function selectProject(projectId: string, destination: WorkspaceSegment = "overview") {
    cachedProjectId = projectId;
    window.localStorage.setItem(SELECTED_PROJECT_KEY, projectId);
    setRememberedProjectId(projectId);
    setPendingSegment(null);
    setProjectPickerOpen(false);
    setIsHovered(false);
    router.push(`/${locale}/projects/${projectId}/${destination}`);
  }

  async function handleDeleteProject(projectId: string) {
    try {
      await deleteProject(projectId);
      if (selectedProjectId === projectId) {
        cachedProjectId = null;
        cachedProjectData = null;
        window.localStorage.removeItem(SELECTED_PROJECT_KEY);
        setRememberedProjectId(null);
      }
      await projects.reload();
    } catch (err) {
      console.error("Failed to delete project", err);
    }
  }

  async function signOut() {
    await logout();
    router.replace(`/${locale}/auth/login`);
  }

  return (
    <>
      <div
        className={cn(
          "relative shrink-0 transition-[width] duration-300 ease-in-out select-none",
          isPinned ? "w-72" : "w-20",
        )}
        onMouseEnter={handleMouseEnter}
        onMouseLeave={handleMouseLeave}
        onFocusCapture={handleFocusCapture}
        onBlurCapture={handleBlurCapture}
      >
        <aside
          className={cn(
            "flex h-full flex-col border-r border-sidebar-border bg-sidebar transition-all duration-300 ease-in-out overflow-x-hidden",
            isPinned
              ? "relative w-72 px-4 py-5"
              : isExpanded
                ? "absolute left-0 top-0 z-40 h-full w-72 bg-sidebar/98 px-4 py-5 shadow-2xl backdrop-blur-md"
                : "relative w-20 px-2.5 py-5 items-center",
          )}
        >
          {/* Header / Logo */}
          {!isExpanded ? (
            <div className="flex h-11 items-center justify-center">
              <Link
                href={`/${locale}/dashboard`}
                title="GEOlyse · Dashboard"
                className="flex size-11 items-center justify-center rounded-2xl text-primary transition-transform hover:scale-105"
              >
                <Image
                  src="/brand/geolyse-icon.png"
                  alt="GEOlyse"
                  width={44}
                  height={44}
                  priority
                  className="size-8 object-contain"
                />
              </Link>
            </div>
          ) : (
            <div className="flex items-center justify-between gap-2">
              <Link href={`/${locale}/dashboard`} className="flex min-w-0 flex-1 items-center gap-3 group">
                <span className="flex h-10 w-20 shrink-0 items-center justify-center transition-transform group-hover:scale-102">
                  <Image
                    src="/brand/thws-logo.png"
                    alt="THWS"
                    width={80}
                    height={34}
                    priority
                    className="h-full w-auto object-contain"
                  />
                </span>
                <span className="min-w-0 flex-1 overflow-hidden py-1">
                  <span aria-label="GEOlyse" className="block leading-tight tracking-tight text-[#e65210] dark:text-[#ff7438]">
                    <span className="font-geolyse-geo text-[1.55rem] font-bold tracking-[-0.08em]">GEO</span>
                    <span className="font-geolyse-lyse ml-0.5 text-[1.62rem] font-semibold tracking-[-0.09em]">lyse</span>
                  </span>
                </span>
              </Link>
              <button
                type="button"
                onClick={togglePin}
                aria-label={
                  isPinned
                    ? de
                      ? "Menüyü Daralt (Fareyle açılır)"
                      : "Collapse menu (opens on hover)"
                    : de
                      ? "Menüyü Sabitle"
                      : "Pin menu open"
                }
                title={
                  isPinned
                    ? de
                      ? "Menüyü Daralt (Fareyle açılır)"
                      : "Collapse menu (opens on hover)"
                    : de
                      ? "Menüyü Sabitle"
                      : "Pin menu open"
                }
                className={cn(
                  "flex size-8 shrink-0 items-center justify-center rounded-lg transition-colors cursor-pointer",
                  isPinned
                    ? "text-sidebar-foreground/50 hover:bg-sidebar-accent hover:text-foreground"
                    : "bg-primary/10 text-primary hover:bg-primary/20",
                )}
              >
                {isPinned ? <PanelLeftClose size={17} /> : <Pin size={17} className="fill-primary" />}
              </button>
            </div>
          )}

          {/* Navigation */}
          <nav className="sidebar-nav mt-6 flex-1 space-y-1 overflow-y-auto overflow-x-hidden w-full">
            {isExpanded ? (
              <p className="px-3 pb-2 text-[11px] font-semibold uppercase tracking-[0.16em] text-sidebar-foreground/55">
                Workspace
              </p>
            ) : (
              <div className="my-2 mx-auto w-6 border-t border-sidebar-border/60" />
            )}

            <SidebarLink
              href={`/${locale}/dashboard`}
              label={labels.dashboard}
              icon={BarChart3}
              active={pathname === `/${locale}/dashboard`}
              collapsed={!isExpanded}
            />
            <SidebarLink
              href={`/${locale}/projects`}
              label={labels.projects}
              icon={FolderKanban}
              active={
                pathname === `/${locale}/projects` || pathname === `/${locale}/projects/new`
              }
              collapsed={!isExpanded}
            />
            <SidebarLink
              href={`/${locale}/benchmarks`}
              label={labels.benchmarks}
              icon={Scale}
              active={pathname.startsWith(`/${locale}/benchmarks`)}
              collapsed={!isExpanded}
            />
            <SidebarLink
              href={`/${locale}/help`}
              label={labels.help}
              icon={HelpCircle}
              active={pathname.startsWith(`/${locale}/help`)}
              collapsed={!isExpanded}
            />

            {isExpanded ? (
              <p className="mt-7 px-3 pb-2 text-[11px] font-semibold uppercase tracking-[0.16em] text-sidebar-foreground/55">
                {labels.workspace}
              </p>
            ) : (
              <div className="my-3 mx-auto w-6 border-t border-sidebar-border/60" />
            )}

            <ProjectSwitcher
              selectedProject={selectedProject}
              labels={labels}
              open={isProjectDialogOpen}
              onOpenChange={(open) => {
                if (open) handleOpenProjectPicker();
                else handleCloseProjectDialog();
              }}
              collapsed={!isExpanded}
            />

            {workspace.map((item) => (
              <WorkspaceLink
                key={item.segment}
                label={item.label}
                icon={item.icon}
                active={
                  pathname === `/${locale}/projects/${selectedProjectId}/${item.segment}` ||
                  (item.segment === "research" &&
                    pathname.startsWith(
                      `/${locale}/projects/${selectedProjectId}/research/`,
                    ))
                }
                onClick={() => goToWorkspace(item.segment)}
                collapsed={!isExpanded}
              />
            ))}
          </nav>

          {/* Footer / Account / Controls */}
          {!isExpanded ? (
            <div className="space-y-3 border-t border-sidebar-border pt-4 flex flex-col items-center w-full">
              <button
                type="button"
                aria-label={labels.theme}
                title={labels.theme}
                onClick={handleToggleTheme}
                className="flex size-10 items-center justify-center rounded-xl bg-sidebar-accent text-sidebar-foreground/70 hover:text-primary cursor-pointer transition-colors"
              >
                {mounted && theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
              </button>
              <CompactLanguageToggle locale={locale} pathname={pathname} />
              <Link
                href={`/${locale}/account`}
                title={profileDisplayName}
                className="flex items-center justify-center p-0.5 rounded-xl transition-transform hover:scale-105"
              >
                {profile.isLoading ? (
                  <span className="size-9 shrink-0 animate-pulse rounded-xl bg-sidebar-foreground/10" />
                ) : (
                  <ProfileAvatar name={profileDisplayName} />
                )}
              </Link>
              <button
                type="button"
                aria-label={labels.logout}
                title={labels.logout}
                onClick={(event) => {
                  event.preventDefault();
                  void signOut();
                }}
                className="flex size-8 items-center justify-center rounded-lg text-sidebar-foreground/55 transition hover:bg-destructive/10 hover:text-destructive cursor-pointer"
              >
                <LogOut size={16} />
              </button>
            </div>
          ) : (
            <div className="space-y-3 border-t border-sidebar-border pt-4 w-full">
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  aria-label={labels.theme}
                  onClick={handleToggleTheme}
                  className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-sidebar-accent text-sidebar-foreground/70 hover:text-primary cursor-pointer transition-colors"
                >
                  {mounted && theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
                </button>
                <LanguageToggle locale={locale} pathname={pathname} />
              </div>
              <Link
                href={`/${locale}/account`}
                className={cn(
                  "group flex items-center gap-3 rounded-2xl border px-3 py-2.5 transition",
                  pathname === `/${locale}/account`
                    ? "border-primary/40 bg-primary/15 text-sidebar-foreground"
                    : "border-sidebar-border bg-sidebar-accent/60 text-sidebar-foreground hover:border-primary/40 hover:bg-sidebar-accent",
                )}
              >
                {profile.isLoading ? (
                  <span className="size-9 shrink-0 animate-pulse rounded-xl bg-sidebar-foreground/10" />
                ) : (
                  <ProfileAvatar name={profileDisplayName} />
                )}
                <span className="min-w-0 flex-1">
                  <span className="block truncate text-sm font-semibold">{profileDisplayName}</span>
                  <span className="block truncate text-[11px] text-sidebar-foreground/55">{profileSubtitle}</span>
                </span>
                <button
                  type="button"
                  aria-label={labels.logout}
                  onClick={(event) => {
                    event.preventDefault();
                    void signOut();
                  }}
                  className="flex size-8 shrink-0 items-center justify-center rounded-lg text-sidebar-foreground/55 transition hover:bg-destructive/10 hover:text-destructive cursor-pointer"
                >
                  <LogOut size={16} />
                </button>
              </Link>
            </div>
          )}

          {selectedProject ? <span className="sr-only">{selectedProject.name}</span> : null}
        </aside>
      </div>

      {isProjectDialogOpen ? (
        <ProjectSelectorDialog
          locale={locale}
          projects={projects.data ?? []}
          loading={projects.isLoading}
          selectedProjectId={selectedProjectId}
          labels={labels}
          onClose={handleCloseProjectDialog}
          onSelect={handleSelectProjectFromDialog}
          onDelete={handleDeleteProject}
        />
      ) : null}
    </>
  );
}

function ProfileAvatar({ name, large = false }: { name: string; large?: boolean }) {
  const palette = ["bg-orange-500", "bg-amber-500", "bg-rose-500", "bg-violet-500", "bg-sky-500"];
  const index = [...name].reduce((sum, character) => sum + character.charCodeAt(0), 0) % palette.length;
  const parts = name.trim().split(/\s+/).filter(Boolean);
  const initial =
    parts.length > 1
      ? (parts[0].charAt(0) + parts[parts.length - 1].charAt(0)).toUpperCase()
      : name.trim().charAt(0).toUpperCase() || "A";
  return (
    <span
      className={cn(
        "flex shrink-0 items-center justify-center rounded-xl font-bold text-white shadow-sm tracking-wider",
        large ? "size-16 text-xl" : "size-9 text-xs",
        palette[index],
      )}
    >
      {initial}
    </span>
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
  clearSearch: string;
  closeProjectSelector: string;
  loadingProjects: string;
  searchHint: string;
  deleteProject: string;
};

function ProjectSwitcher({
  selectedProject,
  labels,
  open,
  onOpenChange,
  collapsed = false,
}: {
  selectedProject: Project | null;
  labels: { selectProject: string };
  open: boolean;
  onOpenChange: (open: boolean) => void;
  collapsed?: boolean;
}) {
  if (collapsed) {
    return (
      <div className="flex justify-center px-1">
        <button
          type="button"
          aria-haspopup="dialog"
          aria-expanded={open}
          onClick={() => onOpenChange(!open)}
          title={
            selectedProject
              ? `${selectedProject.name} (${selectedProject.domain})`
              : labels.selectProject
          }
          className={cn(
            "flex size-11 items-center justify-center rounded-2xl border border-sidebar-border bg-sidebar-accent/70 text-primary shadow-xs hover:border-primary/60 hover:bg-sidebar-accent hover:scale-105 transition-all cursor-pointer",
            open && "border-primary ring-2 ring-primary/20 bg-sidebar-accent",
          )}
        >
          <FolderKanban size={19} />
        </button>
      </div>
    );
  }

  return (
    <div className="relative px-1">
      {/* Sidebar Trigger Button */}
      <button
        type="button"
        aria-haspopup="dialog"
        aria-expanded={open}
        onClick={() => onOpenChange(!open)}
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
        <ChevronsUpDown
          size={16}
          className="shrink-0 text-sidebar-foreground/60 transition-colors group-hover:text-sidebar-foreground"
        />
      </button>
    </div>
  );
}

function SidebarLink({
  href,
  label,
  icon: Icon,
  active,
  collapsed = false,
}: {
  href: string;
  label: string;
  icon: typeof Globe2;
  active: boolean;
  collapsed?: boolean;
}) {
  if (collapsed) {
    return (
      <Link
        href={href}
        title={label}
        className={cn(
          "flex size-11 mx-auto items-center justify-center rounded-xl transition-all",
          active
            ? "bg-primary text-primary-foreground shadow-sm scale-105"
            : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground hover:scale-105",
        )}
      >
        <Icon size={19} />
      </Link>
    );
  }

  return (
    <Link
      href={href}
      className={cn(
        "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors",
        active
          ? "bg-primary text-primary-foreground shadow-sm"
          : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground",
      )}
    >
      <Icon size={17} className="shrink-0" />
      <span className="truncate">{label}</span>
    </Link>
  );
}

function WorkspaceLink({
  label,
  icon: Icon,
  active,
  onClick,
  collapsed = false,
}: {
  label: string;
  icon: typeof Globe2;
  active: boolean;
  onClick: () => void;
  collapsed?: boolean;
}) {
  if (collapsed) {
    return (
      <button
        type="button"
        onClick={onClick}
        title={label}
        className={cn(
          "flex size-11 mx-auto items-center justify-center rounded-xl transition-all cursor-pointer",
          active
            ? "bg-primary text-primary-foreground shadow-sm scale-105"
            : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground hover:scale-105",
        )}
      >
        <Icon size={19} />
      </button>
    );
  }

  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-medium transition-colors cursor-pointer",
        active
          ? "bg-primary text-primary-foreground shadow-sm"
          : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground",
      )}
    >
      <Icon size={17} className="shrink-0" />
      <span className="truncate">{label}</span>
    </button>
  );
}

function CompactLanguageToggle({ locale, pathname }: { locale: string; pathname: string }) {
  const router = useRouter();
  const [, startTransition] = useTransition();
  const isDe = locale === "de";
  const target = isDe ? "en" : "de";

  const handleToggle = () => {
    document.cookie = `NEXT_LOCALE=${target}; path=/; max-age=31536000; SameSite=Lax`;
    const href = pathname.replace(`/${locale}`, `/${target}`);
    startTransition(() => {
      router.replace(href, { scroll: false });
    });
  };

  return (
    <button
      type="button"
      onClick={handleToggle}
      title={isDe ? "Switch to English (EN)" : "Auf Deutsch umschalten (DE)"}
      className="flex size-10 items-center justify-center rounded-xl bg-sidebar-accent font-bold text-xs text-sidebar-foreground hover:text-primary transition-colors cursor-pointer"
    >
      {locale.toUpperCase()}
    </button>
  );
}
function ProjectSelectorDialog({ locale, projects, loading, selectedProjectId, labels, onClose, onSelect, onDelete }: {
  locale: string;
  projects: Project[];
  loading: boolean;
  selectedProjectId: string | null;
  labels: ProjectSwitcherLabels;
  onClose: () => void;
  onSelect: (project: Project) => void;
  onDelete: (projectId: string) => Promise<void>;
}) {
  const [query, setQuery] = useState("");
  const searchRef = useRef<HTMLInputElement>(null);
  const filtered = useMemo(() => {
    const normalized = query.trim().toLocaleLowerCase();
    if (!normalized) return projects;
    return projects.filter((project) => `${project.name} ${project.domain} ${project.keywords?.join(" ") || ""}`.toLocaleLowerCase().includes(normalized));
  }, [projects, query]);

  useEffect(() => {
    const timer = window.setTimeout(() => searchRef.current?.focus(), 50);
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") onClose();
    }
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [onClose]);

  function choose(project: Project) {
    onClose();
    onSelect(project);
  }

  const [mounted, setMounted] = useState(false);
  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) return null;

  return createPortal(
    <div
      role="dialog"
      aria-modal="true"
      aria-label={labels.selectProject}
      className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 p-4 backdrop-blur-md animate-in fade-in-0 duration-200"
      onMouseEnter={(event) => event.stopPropagation()}
      onMouseLeave={(event) => event.stopPropagation()}
      onClick={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-xl overflow-hidden rounded-3xl border border-border bg-card shadow-2xl animate-in zoom-in-95 duration-200">
        <div className="flex items-center gap-3 border-b border-border/80 bg-muted/20 px-5 py-4">
          <Search className="size-5 shrink-0 text-primary" />
          <input ref={searchRef} value={query} onChange={(event) => setQuery(event.target.value)} placeholder={labels.searchProjects} className="h-10 flex-1 bg-transparent text-base font-medium text-foreground placeholder:text-muted-foreground focus:outline-none" />
          {query ? <button type="button" onClick={() => setQuery("")} className="rounded-lg p-1 text-xs text-muted-foreground hover:bg-muted hover:text-foreground">{labels.clearSearch}</button> : null}
          <button type="button" aria-label={labels.closeProjectSelector} onClick={onClose} className="inline-flex size-9 shrink-0 items-center justify-center rounded-xl border border-border bg-background text-muted-foreground transition-colors hover:border-primary/40 hover:text-foreground"><X size={17} /></button>
        </div>

        <div className="max-h-[min(60vh,30rem)] space-y-2.5 overflow-y-auto p-4">
          <p className="px-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-muted-foreground">{labels.projects} ({filtered.length})</p>
          {loading ? <p className="py-10 text-center text-sm text-muted-foreground">{labels.loadingProjects}</p> : !projects.length ? <p className="py-10 text-center text-sm text-muted-foreground">{labels.noProjects}</p> : !filtered.length ? <div className="py-10 text-center"><p className="text-sm font-semibold text-foreground">{labels.noMatches}</p><p className="mt-1 text-xs text-muted-foreground">{labels.searchHint}</p></div> : filtered.map((project) => {
            const isSelected = project.id === selectedProjectId;
            return (
              <div key={project.id} onClick={() => choose(project)} className={cn("group flex w-full cursor-pointer items-center gap-4 rounded-2xl border p-4 text-left transition-all", isSelected ? "border-primary/60 bg-primary/[0.07] ring-1 ring-primary/30 shadow-xs" : "border-border/60 bg-card hover:border-primary/40 hover:bg-muted/50 hover:shadow-xs")}>
                <span className={cn("flex size-11 shrink-0 items-center justify-center rounded-2xl transition-transform group-hover:scale-105", project.status === "active" ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400" : "bg-muted text-muted-foreground")}><Globe2 size={22} /></span>
                <div className="min-w-0 flex-1">
                  <h3 className="text-base font-semibold text-foreground transition-colors group-hover:text-primary">{project.name}</h3>
                  <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground"><span className="font-medium text-foreground/80">{project.domain}</span><span className="size-1 rounded-full bg-muted-foreground/30" /><span>{project.max_urls} URLs · depth {project.max_depth}</span><span className="size-1 rounded-full bg-muted-foreground/30" /><span className={cn("inline-flex items-center gap-1 font-semibold", project.status === "active" ? "text-emerald-600 dark:text-emerald-400" : "text-muted-foreground")}><span className={cn("size-1.5 rounded-full", project.status === "active" ? "bg-emerald-500" : "bg-muted-foreground")} />{labels[project.status]}</span></div>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  {isSelected ? <span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-xs"><Check size={15} strokeWidth={2.5} /></span> : null}
                  <button type="button" title={labels.deleteProject} onClick={(event) => { event.stopPropagation(); const message = locale === "de" ? `Möchten Sie das Projekt "${project.name}" wirklich unwiderruflich löschen?` : `Are you sure you want to permanently delete "${project.name}"?`; if (window.confirm(message)) void onDelete(project.id); }} className="flex size-8 items-center justify-center rounded-xl text-muted-foreground/50 transition-colors hover:bg-destructive/10 hover:text-destructive"><Trash2 size={15} /></button>
                </div>
              </div>
            );
          })}
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border bg-muted/30 px-5 py-3.5">
          <Link onClick={onClose} href={`/${locale}/projects`} className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-border bg-background px-3.5 py-2 text-xs font-semibold text-foreground shadow-xs transition hover:bg-muted"><FolderKanban size={15} className="text-muted-foreground" />{labels.viewAllProjects}</Link>
          <Link onClick={onClose} href={`/${locale}/projects/new`} className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow-sm transition hover:bg-primary/90"><Plus size={15} />{labels.newProject}</Link>
        </div>
      </div>
    </div>,
    document.body
  );
}
function LanguageToggle({ locale, pathname }: { locale: string; pathname: string }) {
  const router = useRouter();
  const [, startTransition] = useTransition();
  const [activeLocale, setActiveLocale] = useState(locale);

  useEffect(() => {
    setActiveLocale(locale);
  }, [locale]);

  // Pre-fetch opposite language in background so switching is instant without freeze
  useEffect(() => {
    const target = locale === "de" ? "en" : "de";
    const href = pathname.replace(`/${locale}`, `/${target}`);
    router.prefetch(href);
  }, [locale, pathname, router]);

  const isEn = activeLocale === "en";

  function switchTo(target: string) {
    if (activeLocale === target) return;
    setActiveLocale(target);

    // Save cookie so middleware is aligned
    document.cookie = `NEXT_LOCALE=${target}; path=/; max-age=31536000; SameSite=Lax`;

    const href = pathname.replace(`/${locale}`, `/${target}`);
    startTransition(() => {
      router.replace(href, { scroll: false });
    });
  }

  function handlePrefetch(target: string) {
    if (target === locale) return;
    const href = pathname.replace(`/${locale}`, `/${target}`);
    router.prefetch(href);
  }

  return (
    <div className="relative flex flex-1 items-center rounded-xl bg-sidebar-accent p-1 text-xs select-none">
      {/* Animated Sliding Background Indicator */}
      <div
        className={cn(
          "absolute top-1 bottom-1 w-[calc(50%-4px)] rounded-lg bg-card shadow-xs transition-all duration-300 ease-out pointer-events-none",
          isEn ? "left-[calc(50%+2px)]" : "left-1",
        )}
      />
      <button
        type="button"
        aria-current={!isEn ? "page" : undefined}
        aria-label="Auf Deutsch umschalten"
        onMouseEnter={() => handlePrefetch("de")}
        onClick={() => switchTo("de")}
        className={cn(
          "relative z-10 flex-1 rounded-lg px-2 py-1 text-center font-bold transition-colors duration-200 cursor-pointer text-xs",
          !isEn ? "text-foreground" : "text-sidebar-foreground/60 hover:text-sidebar-foreground",
        )}
      >
        DE
      </button>
      <button
        type="button"
        aria-current={isEn ? "page" : undefined}
        aria-label="Switch to English"
        onMouseEnter={() => handlePrefetch("en")}
        onClick={() => switchTo("en")}
        className={cn(
          "relative z-10 flex-1 rounded-lg px-2 py-1 text-center font-bold transition-colors duration-200 cursor-pointer text-xs",
          isEn ? "text-foreground" : "text-sidebar-foreground/60 hover:text-sidebar-foreground",
        )}
      >
        EN
      </button>
    </div>
  );
}
