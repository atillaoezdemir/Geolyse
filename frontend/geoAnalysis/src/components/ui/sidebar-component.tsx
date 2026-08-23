"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  LayoutDashboard,
  FileText,
  Search,
  Bot,
  Map,
  Settings,
  Sun,
  Moon,
  ChevronDown,
  Globe,
  LogOut,
  FileBarChart2,
  FlaskConical,
  ListTodo,
} from "lucide-react";
import { useRouter, usePathname } from "next/navigation";
import { useTheme } from "next-themes";
import { cn } from "@/lib/utils";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { logout } from "@/lib/auth";
import { useProjects } from "@/hooks/use-project-data";

interface MenuItem {
  id: string;
  label: string;
  icon: React.ReactNode;
  path: string;
}

export default function Sidebar({ locale = "tr" }: { locale?: string }) {
  const tSidebar = useTranslations("sidebar");
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  const [showPrototype, setShowPrototype] = useState(false);
  const pathname = usePathname();
  const router = useRouter();
  const navRef = useRef<HTMLElement>(null);
  const projects = useProjects();
  const pathProjectId = pathname.match(/\/projects\/([^/]+)/)?.[1];
  const projectId =
    projects.data?.find((project) => project.id === pathProjectId)?.id ??
    projects.data?.find(
      (project) =>
        project.name.toLowerCase() === pathProjectId?.toLowerCase() ||
        project.domain.replace(/^www\./, "").toLowerCase() === pathProjectId?.toLowerCase(),
    )?.id ??
    projects.data?.[0]?.id;

  async function handleLogout() {
    await logout();
    router.replace(`/${locale}/auth/login`);
  }

  useEffect(() => {
    setMounted(true);
  }, []);

  // Paths that live under /projects/:id/ but are NOT "Data & Metrics" sub-items
  const projectBase = projectId ? `/${locale}/projects/${projectId}` : `/${locale}/projects`;
  const prototypePaths = useMemo(
    () => new Set([
      `${projectBase}/ai-engines`,
      `${projectBase}/geo-insights`,
      `${projectBase}/keywords`,
    ]),
    [projectBase]
  );

  const isOnPrototypePage = prototypePaths.has(pathname);
  const isOnSettingsPage = pathname === `${projectBase}/settings`;

  // "Data & Metrics" sub-items should only show when on overview/geo-score/recommendations
  const isInsideProject =
    pathname.startsWith(`${projectBase}/`) &&
    !isOnSettingsPage &&
    !isOnPrototypePage;

  // Auto-collapse prototype section when navigating away from prototype pages
  useEffect(() => {
    if (!isOnPrototypePage) {
      setShowPrototype(false);
    }
  }, [pathname]); // eslint-disable-line react-hooks/exhaustive-deps

  const handlePrototypeToggle = useCallback(() => {
    setShowPrototype((prev) => {
      const next = !prev;
      if (next) {
        requestAnimationFrame(() => {
          navRef.current?.scrollTo({
            top: navRef.current.scrollHeight,
            behavior: "smooth",
          });
        });
      }
      return next;
    });
  }, []);

  const mainNavItems: MenuItem[] = useMemo(
    () => [
      { id: "dashboard", icon: <LayoutDashboard size={16} />, label: tSidebar("dashboard"), path: `/${locale}/dashboard` },
      { id: "site", icon: <Globe size={16} />, label: tSidebar("projects"), path: projectId ? `${projectBase}/overview` : projectBase },
      { id: "tasks", icon: <ListTodo size={16} />, label: tSidebar("tasks"), path: `/${locale}/tasks` },
      { id: "reports", icon: <FileText size={16} />, label: tSidebar("reports"), path: `/${locale}/recommendations` },
      { id: "site_fetch", icon: <Globe size={16} />, label: tSidebar("site_fetch"), path: `/${locale}/admin/site-fetch` },
      { id: "settings", icon: <Settings size={16} />, label: tSidebar("sub_settings"), path: projectId ? `${projectBase}/settings` : projectBase },
    ],
    [locale, tSidebar, projectBase, projectId]
  );

  const projectSubItems = useMemo(
    () => [
      { label: tSidebar("sub_overview"), path: `${projectBase}/overview` },
      { label: tSidebar("sub_geo_score"), path: `${projectBase}/geo-score` },
      { label: tSidebar("sub_recommendations"), path: `${projectBase}/recommendations` },
    ],
    [tSidebar, projectBase]
  );

  const prototypeNavItems: MenuItem[] = useMemo(
    () => [
      { id: "ai_engines", icon: <Bot size={16} />, label: tSidebar("sub_ai_engines"), path: `${projectBase}/ai-engines` },
      { id: "geo_insights", icon: <Map size={16} />, label: tSidebar("sub_geo_insights"), path: `${projectBase}/geo-insights` },
      { id: "keywords", icon: <Search size={16} />, label: tSidebar("sub_keywords"), path: `${projectBase}/keywords` },
    ],
    [tSidebar, projectBase]
  );

  return (
    <aside className="relative z-20 flex h-full w-64 shrink-0 flex-col border-r border-sidebar-border bg-sidebar">
      {/* Brand header */}
      <div className="px-4 pb-4 pt-5">
        <button
          onClick={() => router.push(`/${locale}/dashboard`)}
          className="flex w-full items-center gap-2.5 rounded-xl text-left transition-opacity hover:opacity-90"
        >
          <div className="flex size-9 items-center justify-center rounded-xl bg-primary text-primary-foreground shadow-md shadow-primary/15">
            <FileBarChart2 size={18} />
          </div>
          <p className="text-[15px] font-bold tracking-tight text-foreground">GeoAnalysis</p>
        </button>
      </div>

      {/* Navigation */}
      <nav
        ref={navRef}
        className="sidebar-nav flex-1 space-y-0.5 overflow-y-auto px-3 pt-2"
      >
        {mainNavItems.map((item) => {
          const isActive =
            pathname === item.path ||
            (item.id === "site" && isInsideProject);

          return (
            <div key={item.id} className="space-y-0.5">
              <Link
                href={item.path}
                className={cn(
                  "flex w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-[13px] font-medium transition-colors",
                  isActive
                    ? "bg-primary text-primary-foreground"
                    : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
                )}
              >
                <span className={cn("shrink-0", isActive ? "opacity-100" : "opacity-60")}>{item.icon}</span>
                <span>{item.label}</span>
              </Link>

              {item.id === "site" && isInsideProject && (
                <div className="ml-5 space-y-0.5 border-l border-border pl-3 pt-1">
                  {projectSubItems.map((sub) => (
                    <Link
                      key={sub.path}
                      href={sub.path}
                      className={cn(
                        "block rounded-lg px-2.5 py-1.5 text-[12px] transition-colors",
                        pathname === sub.path
                          ? "bg-muted font-medium text-foreground"
                          : "text-muted-foreground hover:bg-muted hover:text-foreground"
                      )}
                    >
                      {sub.label}
                    </Link>
                  ))}
                </div>
              )}
            </div>
          );
        })}

        <div className="space-y-0.5">
          <button
            type="button"
            onClick={handlePrototypeToggle}
            className={cn(
              "flex w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-[13px] font-medium transition-colors",
              showPrototype
                ? "bg-primary text-primary-foreground"
                : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
            )}
          >
            <span className={cn("shrink-0", showPrototype ? "opacity-100" : "opacity-60")}>
              <FlaskConical size={16} />
            </span>
            <span>{tSidebar("prototype_section")}</span>
          </button>

          {showPrototype && (
            <div className="ml-5 space-y-0.5 border-l border-border pl-3 pt-1">
              {prototypeNavItems.map((item) => {
                const isActive = pathname === item.path;

                return (
                  <Link
                    key={item.id}
                    href={item.path}
                    className={cn(
                      "block rounded-lg px-2.5 py-1.5 text-[12px] transition-colors",
                      isActive
                        ? "bg-muted font-medium text-foreground"
                        : "text-muted-foreground hover:bg-muted hover:text-foreground"
                    )}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </div>
          )}
        </div>
      </nav>

      {/* Footer controls */}
      <div className="space-y-2 border-t border-sidebar-border px-3 py-3">
        <div className="flex items-center gap-1.5">
          <button
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            className="rounded-lg bg-muted p-2 text-muted-foreground transition-colors hover:bg-sidebar-accent hover:text-foreground"
          >
            {mounted ? (theme === "dark" ? <Sun size={14} /> : <Moon size={14} />) : <Sun size={14} />}
          </button>

          <div className="relative flex-1 group/lang">
            <button
              type="button"
              className="flex w-full items-center gap-2 rounded-lg bg-muted px-2.5 py-2 text-muted-foreground transition-colors hover:bg-sidebar-accent hover:text-foreground"
            >
              <span className="text-sm">{locale === 'tr' ? '🇹🇷' : locale === 'en' ? '🇺🇸' : '🇩🇪'}</span>
              <span className="flex-1 text-left text-[11px] font-medium uppercase tracking-wide">{locale}</span>
              <ChevronDown size={12} className="opacity-40 transition-transform duration-300 group-hover/lang:rotate-180" />
            </button>
            <div className="invisible absolute bottom-full left-0 z-[100] mb-1.5 w-full min-w-[140px] translate-y-2 overflow-hidden rounded-xl border border-border bg-card opacity-0 shadow-xl transition-all duration-300 group-hover/lang:visible group-hover/lang:translate-y-0 group-hover/lang:opacity-100">
              {[
                { code: 'tr', flag: '🇹🇷', label: 'Türkçe' },
                { code: 'en', flag: '🇺🇸', label: 'English' },
                { code: 'de', flag: '🇩🇪', label: 'Deutsch' }
              ].map((lang) => (
                <button
                  key={lang.code}
                  type="button"
                  onClick={(e) => {
                    e.preventDefault();
                    e.stopPropagation();

                    const segments = pathname.split('/');
                    const supportedLocales = ['en', 'tr', 'de'];

                    let newPathname;
                    if (segments.length > 1 && supportedLocales.includes(segments[1])) {
                      segments[1] = lang.code;
                      newPathname = segments.join('/');
                    } else {
                      newPathname = `/${lang.code}${pathname.startsWith('/') ? pathname : '/' + pathname}`;
                    }

                    router.push(newPathname);
                  }}
                  className={cn(
                    "flex w-full items-center gap-2 px-2.5 py-2 text-left text-[12px] hover:bg-muted",
                    locale === lang.code ? "text-primary bg-primary/5" : "text-foreground"
                  )}
                >
                  <span className="text-sm">{lang.flag}</span>
                  <span className="flex-1">{lang.label}</span>
                  {locale === lang.code && <div className="size-1 rounded-full bg-primary" />}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2.5 rounded-xl border border-border bg-card/50 px-3 py-2.5">
          <div className="flex size-7 shrink-0 items-center justify-center rounded-lg bg-accent text-[10px] font-bold text-accent-foreground">
            YE
          </div>
          <div className="flex-1 overflow-hidden">
            <p className="truncate text-[12px] font-medium text-foreground">Yusuf Eren</p>
          </div>
          <button
            onClick={handleLogout}
            className="rounded-lg p-1.5 text-muted-foreground transition-colors hover:bg-rose-500/10 hover:text-rose-500"
          >
            <LogOut size={13} />
          </button>
        </div>
      </div>
    </aside>
  );
}
