"use client";

import { Globe } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";

import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { useProjects } from "@/hooks/use-project-data";

export default function ProjectsPage() {
  const { locale } = useParams<{ locale: string }>();
  const projects = useProjects();
  if (projects.isLoading || projects.error || !projects.data?.length) {
    return <ResourceState loading={projects.isLoading} error={projects.error} empty={!projects.isLoading && !projects.error && projects.data?.length === 0} onRetry={projects.reload} />;
  }
  return (
    <div className="space-y-6">
      <div><h1 className="text-3xl font-bold">Projects</h1><p className="mt-1 text-muted-foreground">Universities configured for analysis.</p></div>
      <div className="grid gap-4 lg:grid-cols-2">
        {projects.data.map((project) => (
          <article key={project.id} className="rounded-lg border p-5">
            <div className="flex items-start justify-between gap-4">
              <div><Globe size={18} className="text-primary" /><h2 className="mt-3 text-xl font-semibold">{project.name}</h2><p className="text-sm text-muted-foreground">{project.domain}</p></div>
              <span className="rounded-full border px-3 py-1 text-xs">{project.status}</span>
            </div>
            <p className="mt-5 text-sm text-muted-foreground">Last scan: {formatTimestamp(project.last_scan_at)}</p>
            <p className="mt-2 text-sm text-muted-foreground">{project.keywords.length} configured keywords</p>
            <Link className="mt-5 inline-flex rounded-md bg-primary px-4 py-2 text-sm text-primary-foreground" href={`/${locale}/projects/${project.id}/overview`}>Open project</Link>
          </article>
        ))}
      </div>
    </div>
  );
}
