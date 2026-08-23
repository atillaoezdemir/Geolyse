"use client";

import { BarChart3, FileText, LayoutDashboard } from "lucide-react";
import Link from "next/link";
import { useEffect } from "react";
import { useParams, usePathname, useRouter } from "next/navigation";

import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { useProjects } from "@/hooks/use-project-data";
import { cn } from "@/lib/utils";

function normalizeProjectKey(value: string): string {
  return value.toLowerCase().replace(/^www\./, "").replace(/[^a-z0-9]/g, "");
}

export default function ProjectDetailLayout({ children }: { children: React.ReactNode }) {
  const params = useParams<{ id: string; locale: string }>();
  const pathname = usePathname();
  const router = useRouter();
  const projects = useProjects();
  const routeKey = normalizeProjectKey(params.id);
  const project =
    projects.data?.find((item) => item.id === params.id) ??
    projects.data?.find(
      (item) =>
        normalizeProjectKey(item.name) === routeKey ||
        normalizeProjectKey(item.domain) === routeKey,
    ) ??
    projects.data?.[0];
  const needsCanonicalRedirect = Boolean(project && project.id !== params.id);

  useEffect(() => {
    if (!project || project.id === params.id) return;
    router.replace(pathname.replace(`/projects/${params.id}`, `/projects/${project.id}`));
  }, [params.id, pathname, project, router]);

  if (projects.isLoading || needsCanonicalRedirect) {
    return <ResourceState loading error={null} />;
  }

  const specialPage =
    pathname.endsWith("/settings") ||
    pathname.endsWith("/ai-engines") ||
    pathname.endsWith("/geo-insights") ||
    pathname.endsWith("/keywords");
  const projectId = project?.id ?? params.id;
  const nav = [
    ["Overview", LayoutDashboard, "overview"],
    ["GEO score", BarChart3, "geo-score"],
    ["Reports", FileText, "recommendations"],
  ] as const;

  return (
    <div className="space-y-6">
      {!specialPage && (
        <>
          <header className="border-b pb-5">
            <h1 className="text-3xl font-bold">{project?.name ?? "Project"}</h1>
            <p className="mt-1 text-muted-foreground">{project?.domain ?? "Not available"}</p>
            <p className="mt-2 text-sm text-muted-foreground">
              Last scan: {formatTimestamp(project?.last_scan_at ?? null)}
            </p>
          </header>
          <nav className="flex flex-wrap gap-2 border-b pb-4">
            {nav.map(([label, Icon, segment]) => {
              const href = `/${params.locale}/projects/${projectId}/${segment}`;
              return (
                <Link
                  key={segment}
                  href={href}
                  className={cn(
                    "inline-flex items-center gap-2 rounded-md px-3 py-2 text-sm",
                    pathname === href
                      ? "bg-primary text-primary-foreground"
                      : "hover:bg-muted",
                  )}
                >
                  <Icon size={16} />
                  {label}
                </Link>
              );
            })}
          </nav>
        </>
      )}
      {children}
    </div>
  );
}
