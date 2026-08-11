"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  LayoutDashboard,
  FileText,
  Search,
  Bot,
  Map,
  Settings,
  ChevronUp,
  Sun,
  Moon,
  ChevronDown,
  Globe,
  LogOut,
  FileBarChart2,
} from "lucide-react";
import { useRouter, usePathname } from "next/navigation";
import { useTheme } from "next-themes";
import { cn } from "@/lib/utils";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { trackedProject } from "@/lib/mock-project";
import { logout } from "@/lib/auth";

interface MenuItem {
  id: string;
  label: string;
  icon: React.ReactNode;
  path: string;
}

export default function Sidebar({ locale = "tr" }: { locale?: string }) {
  const tSidebar = useTranslations("sidebar");
  const tThws = useTranslations("thws");
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  const [mode, setMode] = useState<"thws" | "full">("thws");
  const pathname = usePathname();
  const router = useRouter();

  async function handleLogout() {
    await logout();
    router.replace(`/${locale}/auth/login`);
  }

  useEffect(() => {
    setMounted(true);
  }, []);

  const mainNavItems: MenuItem[] = useMemo(
    () => [
      { id: "dashboard", icon: <LayoutDashboard size={18} />, label: tSidebar("dashboard"), path: `/${locale}/dashboard` },
      { id: "site", icon: <Globe size={18} />, label: tSidebar("projects"), path: `/${locale}/projects/${trackedProject.id}/overview` },
      { id: "reports", icon: <FileText size={18} />, label: tSidebar("reports"), path: `/${locale}/recommendations` },
      { id: "site_fetch", icon: <Globe size={18} />, label: tSidebar("site_fetch"), path: `/${locale}/admin/site-fetch` },
      { id: "ai_pipeline", icon: <Settings size={18} />, label: tSidebar("ai_pipeline"), path: `/${locale}/admin/ai-pipeline` },
    ],
    [locale, tSidebar]
  );

  const projectSubItems = useMemo(
    () => [
      { label: tSidebar("sub_overview"), path: `/${locale}/projects/${trackedProject.id}/overview` },
      { label: tSidebar("sub_geo_score"), path: `/${locale}/projects/${trackedProject.id}/geo-score` },
      { label: tSidebar("sub_recommendations"), path: `/${locale}/projects/${trackedProject.id}/recommendations` },
    ],
    [locale, tSidebar]
  );

  const fullNavItems: MenuItem[] = useMemo(
    () => [
      { id: "project_summary", icon: <Globe size={18} />, label: tSidebar("project_summary"), path: `/${locale}/projects` },
      { id: "keywords", icon: <Search size={18} />, label: tSidebar("sub_keywords"), path: `/${locale}/projects/${trackedProject.id}/keywords` },
      { id: "ai_engines", icon: <Bot size={18} />, label: tSidebar("sub_ai_engines"), path: `/${locale}/projects/${trackedProject.id}/ai-engines` },
      { id: "site_fetch", icon: <Globe size={18} />, label: tSidebar("site_fetch"), path: `/${locale}/admin/site-fetch` },
      { id: "ai_pipeline", icon: <Settings size={18} />, label: tSidebar("ai_pipeline"), path: `/${locale}/admin/ai-pipeline` },
      { id: "geo_insights", icon: <Map size={18} />, label: tSidebar("sub_geo_insights"), path: `/${locale}/projects/${trackedProject.id}/geo-insights` },
      { id: "settings", icon: <Settings size={18} />, label: tSidebar("sub_settings"), path: `/${locale}/projects/${trackedProject.id}/settings` },
    ],
    [locale, tSidebar]
  );

  const isInsideProject = pathname.includes(`/${locale}/projects/${trackedProject.id}/`);

  return (
    <aside className="flex h-full w-72 shrink-0 flex-col border-r border-sidebar-border bg-sidebar">
      <div className="border-b border-sidebar-border px-5 py-6">
        <button
          onClick={() => router.push(`/${locale}/dashboard`)}
          className="flex w-full items-center gap-3 rounded-2xl text-left transition-opacity hover:opacity-90"
        >
          <div className="flex size-11 items-center justify-center rounded-2xl bg-primary text-primary-foreground shadow-lg shadow-primary/15">
            <FileBarChart2 size={22} />
          </div>
          <div>
            <p className="text-lg font-bold tracking-tight text-foreground">GeoAnalysis</p>
            <p className="text-xs text-muted-foreground">{tThws("mode_subtitle")}</p>
          </div>
        </button>
      </div>

      <nav className="flex-1 space-y-1 px-4">
        {mainNavItems.map((item) => {
          const isActive =
            pathname === item.path ||
            (item.id === "site" && pathname.startsWith(`/${locale}/projects/${trackedProject.id}`));

          return (
            <div key={item.id} className="space-y-1">
              <Link
                href={item.path}
                className={cn(
                  "flex w-full items-center gap-3 rounded-2xl px-3 py-3 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary text-primary-foreground"
                    : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
                )}
              >
                <span className={cn(isActive ? "opacity-100" : "opacity-70")}>{item.icon}</span>
                <span>{item.label}</span>
              </Link>

              {item.id === "site" && isInsideProject && (
                <div className="ml-4 space-y-1 border-l border-border pl-4 pt-2">
                  {projectSubItems.map((sub) => (
                    <Link
                      key={sub.path}
                      href={sub.path}
                      className={cn(
                        "block rounded-xl px-3 py-2 text-sm transition-colors",
                        pathname === sub.path ? "bg-muted text-foreground" : "text-muted-foreground hover:bg-muted hover:text-foreground"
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

        {mode === "full" && (
          <div className="mt-6 space-y-2">
            <p className="px-3 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
              {tSidebar("full_mode_section")}
            </p>
            {fullNavItems.map((item) => {
              const isActive = pathname === item.path;

              return (
                <Link
                  key={item.id}
                  href={item.path}
                  className={cn(
                    "flex w-full items-center gap-3 rounded-2xl px-3 py-3 text-sm font-medium transition-colors",
                    isActive
                      ? "bg-muted text-foreground"
                      : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
                  )}
                >
                  <span className={cn(isActive ? "opacity-100" : "opacity-70")}>{item.icon}</span>
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>
        )}
      </nav>

      <div className="space-y-3 border-t border-sidebar-border px-4 py-4">
        <button
          type="button"
          onClick={() => setMode((current) => (current === "thws" ? "full" : "thws"))}
          className="flex w-full items-center justify-between rounded-2xl border border-border bg-card px-4 py-3 text-left transition-colors hover:bg-muted"
        >
          <div>
            <p className="text-sm font-medium text-foreground">
              {mode === "thws" ? tSidebar("full_mode_title") : tSidebar("thws_mode_title")}
            </p>
            <p className="text-xs text-muted-foreground">
              {mode === "thws" ? tSidebar("full_mode_subtitle") : tSidebar("thws_mode_subtitle")}
            </p>
          </div>
          {mode === "thws" ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </button>

        <div className="flex items-center gap-2">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
              className="flex-1 rounded-2xl bg-muted p-3 transition-colors hover:bg-sidebar-accent"
            >
              {mounted ? (theme === "dark" ? <Sun size={18} /> : <Moon size={18} />) : <Sun size={18} />}
            </button>
          </div>

          <div className="relative flex-1 group/lang">
            <button 
              type="button"
              className="flex w-full items-center gap-3 rounded-2xl bg-muted p-3 transition-colors hover:bg-sidebar-accent"
            >
              <span className="text-xl">{locale === 'tr' ? '🇹🇷' : locale === 'en' ? '🇺🇸' : '🇩🇪'}</span>
              <span className="flex-1 text-left text-sm font-medium uppercase">{locale}</span>
              <ChevronDown size={14} className="opacity-50 transition-transform duration-300 group-hover/lang:rotate-180" />
            </button>
            <div className="invisible absolute bottom-full left-0 z-[100] mb-2 w-full min-w-[160px] translate-y-2 overflow-hidden rounded-2xl border border-border bg-card opacity-0 shadow-2xl transition-all duration-300 group-hover/lang:visible group-hover/lang:translate-y-0 group-hover/lang:opacity-100">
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
                    "flex w-full items-center gap-3 p-3 text-left text-sm hover:bg-muted", 
                    locale === lang.code ? "text-primary bg-primary/5" : "text-foreground"
                  )}
                >
                  <span className="text-lg">{lang.flag}</span>
                  <span className="flex-1">{lang.label}</span>
                  {locale === lang.code && <div className="size-1.5 rounded-full bg-primary" />}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-card p-4">
          <div className="flex items-center gap-3">
            <div className="flex size-10 shrink-0 items-center justify-center rounded-2xl bg-accent text-xs font-bold text-accent-foreground shadow-inner">
              YE
            </div>
            <div className="flex-1 overflow-hidden">
              <p className="truncate text-sm font-medium text-foreground">Yusuf Eren</p>
              <p className="truncate text-xs text-muted-foreground">Demo sahibi</p>
            </div>
            <button
              onClick={handleLogout}
              className="rounded-xl p-2 transition-colors hover:bg-rose-500/10 hover:text-rose-500"
            >
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </div>
    </aside>
  );
}
