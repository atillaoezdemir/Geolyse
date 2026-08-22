"use client";

import { BarChart3, FileText, Globe, LayoutDashboard } from "lucide-react";
import { cn } from "@/lib/utils";
import { useParams, usePathname } from "next/navigation";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { trackedProject } from "@/lib/mock-project";

export default function ProjectDetailLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const params = useParams();
  const pathname = usePathname();
  const id = params.id;
  const locale = params.locale as string;
  const tSidebar = useTranslations("sidebar");
  const tProject = useTranslations("project_detail");
  const isSettingsPage = pathname === `/${locale}/projects/${id}/settings`;
  const isPrototypePage = [
    `/${locale}/projects/${id}/ai-engines`,
    `/${locale}/projects/${id}/geo-insights`,
    `/${locale}/projects/${id}/keywords`,
  ].includes(pathname);

  const navItems = [
    { label: tSidebar("sub_overview"), icon: LayoutDashboard, href: `/${locale}/projects/${id}/overview` },
    { label: tSidebar("sub_geo_score"), icon: BarChart3, href: `/${locale}/projects/${id}/geo-score` },
    { label: tSidebar("sub_recommendations"), icon: FileText, href: `/${locale}/projects/${id}/recommendations` },
  ];

  return (
    <div className="space-y-8">
      {!isSettingsPage && !isPrototypePage && (
        <>
          <div className="rounded-3xl border border-border bg-background p-8">
            <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
              <div>
                <div className="flex items-center gap-3 text-muted-foreground">
                  <Globe size={18} />
                  <span className="text-sm">{tProject("active_domain")}</span>
                </div>
                <h1 className="mt-4 text-4xl font-bold tracking-tight text-foreground">{trackedProject.name}</h1>
                <p className="mt-2 text-lg text-muted-foreground">{trackedProject.domain}</p>
                <p className="mt-3 text-sm text-muted-foreground">{tProject("last_scan")}: {trackedProject.lastScan}</p>
              </div>

              <div className="rounded-3xl bg-muted px-6 py-5 text-center">
                <p className="text-xs text-muted-foreground">{tProject("current_geo_score")}</p>
                <p className="mt-2 text-5xl font-bold text-primary">%{trackedProject.currentScore}</p>
              </div>
            </div>
          </div>
        </>
      )}

      {!isSettingsPage && !isPrototypePage && (
        <div className="flex flex-wrap gap-2 rounded-2xl border border-border bg-background p-2">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm transition-colors",
                  isActive ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:bg-muted hover:text-foreground"
                )}
              >
                <item.icon size={16} />
                {item.label}
              </Link>
            );
          })}
        </div>
      )}

      <div className="min-h-[400px]">{children}</div>
    </div>
  );
}
