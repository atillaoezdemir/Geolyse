"use client";

import { useMemo } from "react";
import { useParams } from "next/navigation";
import {
  ArrowRight,
  FolderKanban,
  Globe2,
  Sparkles,
  Wrench,
} from "lucide-react";
import Link from "next/link";

import { ResourceState } from "@/components/project/resource-state";
import { useProjects } from "@/hooks/use-project-data";

export default function GlobalTasksPage() {
  const { locale } = useParams<{ locale: string }>();
  const projects = useProjects();
  const de = locale === "de";

  const data = useMemo(() => projects.data || [], [projects.data]);

  if (projects.isLoading || projects.error || !projects.data) {
    return (
      <ResourceState
        loading={projects.isLoading}
        error={projects.error}
        onRetry={projects.reload}
      />
    );
  }

  return (
    <div className="w-full space-y-6 pb-12">
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-sm font-semibold text-primary">
              {de ? "Zentrales Aufgaben-Hub" : "Central Task Hub"}
            </p>
            <h1 className="mt-1 text-3xl font-semibold tracking-tight">
              {de ? "Aufgaben & GEO-Empfehlungen" : "Tasks & Recommendations"}
            </h1>
            <p className="mt-2 max-w-3xl text-sm text-muted-foreground leading-relaxed">
              {de
                ? "Wählen Sie ein Hochschulprojekt aus, um konkrete KI-Sichtbarkeits- und GEO-Optimierungsaufgaben für einzelne Seiten zu bearbeiten."
                : "Select a university project to review and manage actionable AI visibility and GEO optimization tasks for individual pages."}
            </p>
          </div>
          <Link
            href={`/${locale}/projects`}
            className="inline-flex items-center gap-2 rounded-xl border border-border bg-background px-4 py-2.5 text-xs font-semibold text-foreground transition-colors hover:bg-muted shadow-sm"
          >
            <FolderKanban size={14} className="text-muted-foreground" />
            {de ? "Alle Projekte ansehen" : "View All Projects"}
          </Link>
        </div>

        <div className="mt-7 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <article className="rounded-2xl border bg-background/50 p-5 space-y-1">
            <span className="text-xs font-semibold text-muted-foreground">{de ? "Aktive Projekte" : "Active Projects"}</span>
            <p className="text-3xl font-bold tracking-tight text-foreground">{data.length}</p>
            <p className="text-[11px] text-muted-foreground">{de ? "Eingerichtete Hochschuldomains" : "Configured university domains"}</p>
          </article>
          <article className="rounded-2xl border bg-background/50 p-5 space-y-1">
            <span className="text-xs font-semibold text-muted-foreground">{de ? "Optimierungsfokus" : "Optimization Focus"}</span>
            <p className="text-3xl font-bold tracking-tight text-primary">GEO Score</p>
            <p className="text-[11px] text-muted-foreground">{de ? "LLM-Zitierfähigkeit & strukturierte Daten" : "LLM citation authority & structured data"}</p>
          </article>
          <article className="rounded-2xl border bg-background/50 p-5 space-y-1">
            <span className="text-xs font-semibold text-muted-foreground">{de ? "KI-Assistent" : "AI Assistant"}</span>
            <div className="flex items-center gap-1.5 text-emerald-600 dark:text-emerald-400 font-bold text-lg pt-1">
              <Sparkles size={18} />
              <span>{de ? "Automatische Code-Snippets" : "Auto Code Snippets"}</span>
            </div>
            <p className="text-[11px] text-muted-foreground">{de ? "Bereitgestellte JSON-LD & Content-Lösungen" : "Pre-built JSON-LD & content fixes"}</p>
          </article>
        </div>
      </header>

      <section className="space-y-4">
        <h2 className="text-lg font-semibold tracking-tight text-foreground">
          {de ? "Projekte mit offenen Aufgaben" : "Projects & Task Workspaces"}
        </h2>

        {data.length ? (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {data.map((project) => (
              <Link
                key={project.id}
                href={`/${locale}/projects/${project.id}/recommendations`}
                className="group relative rounded-3xl border bg-card p-6 shadow-sm transition-all hover:border-primary/50 hover:shadow-md space-y-5"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-primary/10 text-primary group-hover:scale-105 transition-transform">
                    <Wrench size={20} />
                  </div>
                  <span className="inline-flex items-center gap-1 rounded-full bg-muted px-2.5 py-1 text-xs font-semibold text-muted-foreground group-hover:text-foreground">
                    <Globe2 size={12} />
                    {project.domain}
                  </span>
                </div>

                <div className="space-y-1.5">
                  <h3 className="text-base font-semibold text-foreground group-hover:text-primary transition-colors">
                    {project.name}
                  </h3>
                  <p className="truncate text-xs text-muted-foreground">{project.website_url}</p>
                </div>

                <div className="flex items-center justify-between border-t pt-4 text-xs font-medium">
                  <span className="text-muted-foreground group-hover:text-foreground">
                    {de ? "Aufgaben & Empfehlungen öffnen" : "Open Tasks & Recommendations"}
                  </span>
                  <ArrowRight size={14} className="text-primary transition-transform group-hover:translate-x-1" />
                </div>
              </Link>
            ))}
          </div>
        ) : (
          <div className="rounded-3xl border border-dashed p-12 text-center space-y-3">
            <Globe2 className="mx-auto text-muted-foreground" size={28} />
            <p className="text-sm font-semibold text-foreground">
              {de ? "Noch keine Projekte angelegt" : "No projects configured yet"}
            </p>
            <Link
              href={`/${locale}/projects/new`}
              className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground"
            >
              {de ? "Erstes Projekt anlegen" : "Create first project"}
            </Link>
          </div>
        )}
      </section>
    </div>
  );
}
