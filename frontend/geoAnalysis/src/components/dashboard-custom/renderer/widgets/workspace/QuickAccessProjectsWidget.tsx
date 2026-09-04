"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, FolderKanban } from "lucide-react";
import { WorkspaceContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function QuickAccessProjectsWidget({ context }: { context: WorkspaceContextData }) {
  const { overview, locale } = context;
  const isDe = locale === "de";
  const projects = useMemo(() => {
    return [...overview.projects].sort((a, b) => (b.score ?? 0) - (a.score ?? 0));
  }, [overview.projects]);

  return (
    <article className="h-full w-full overflow-hidden flex flex-col">
      <div className="flex flex-wrap items-start justify-between gap-3 p-4 pb-3 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-8 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <FolderKanban size={16} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Schnellzugriff Projekte" : "Quick Access Projects"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe ? "GEO-Scores und Status-Übersicht" : "GEO Scores and status summary"}
            </p>
          </div>
        </div>
        <Link
          href={`/${locale}/projects`}
          className="inline-flex items-center gap-1 text-xs font-semibold text-primary hover:underline"
        >
          <span>{isDe ? "Alle anzeigen" : "View all"}</span>
          <ArrowRight size={13} />
        </Link>
      </div>

      <div className="flex-1 min-h-0 h-full overflow-y-auto border-t bg-muted/[0.08] p-4">
        {projects.length > 0 ? (
          <div className="grid gap-3 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 auto-rows-fr">
            {projects.map((project) => {
              const hasAttention = project.open_actions > 0 || (project.urls_failed + project.pdfs_failed) > 0;
              const cov = Math.round(project.score_coverage || 0);
              return (
                <Link
                  key={project.project.id}
                  href={`/${locale}/projects/${project.project.id}/overview`}
                  className="group rounded-2xl border bg-card p-4 transition hover:border-primary/50 hover:shadow-md flex flex-col justify-between h-full"
                >
                  <div>
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-xs font-bold text-foreground group-hover:text-primary transition-colors">
                          {project.project.name}
                        </p>
                        <p className="truncate text-[10px] font-mono text-muted-foreground mt-0.5">
                          {project.project.domain}
                        </p>
                      </div>
                      <div className="text-right shrink-0">
                        <span className="text-base font-black text-foreground">
                          {project.score !== null ? project.score.toFixed(1) : "—"}
                        </span>
                        {project.score_delta !== null && (
                          <span
                            className={cn(
                              "block text-[10px] font-bold leading-none mt-0.5",
                              project.score_delta > 0
                                ? "text-emerald-600 dark:text-emerald-400"
                                : project.score_delta < 0
                                  ? "text-rose-600 dark:text-rose-400"
                                  : "text-muted-foreground",
                            )}
                          >
                            {project.score_delta > 0 ? "+" : ""}
                            {project.score_delta.toFixed(1)}
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Coverage Progress Bar */}
                    <div className="mt-3">
                      <div className="flex items-center justify-between text-[10px] text-muted-foreground mb-1">
                        <span>{isDe ? "Abdeckung" : "Coverage"}</span>
                        <span className="font-semibold text-foreground">{cov}%</span>
                      </div>
                      <div className="h-1.5 w-full overflow-hidden rounded-full bg-muted">
                        <div
                          className="h-full rounded-full bg-primary transition-all duration-500"
                          style={{ width: `${cov}%` }}
                        />
                      </div>
                    </div>
                  </div>

                  <div className="mt-3 pt-2.5 border-t border-border/60 flex items-center justify-between text-[11px] text-muted-foreground">
                    <span className="text-[10px] text-muted-foreground">
                      {project.scored_pages}/{project.total_pages} {isDe ? "URLs" : "URLs"}
                    </span>
                    {hasAttention ? (
                      <span className="font-bold text-amber-600 dark:text-amber-400">
                        {project.open_actions} {isDe ? "Aufgaben" : "actions"}
                      </span>
                    ) : (
                      <span className="text-emerald-600 dark:text-emerald-400 flex items-center gap-1 font-semibold text-[10px]">
                        <CheckCircle2 size={12} />
                        <span>{isDe ? "Bereit" : "Ready"}</span>
                      </span>
                    )}
                  </div>
                </Link>
              );
            })}
          </div>
        ) : (
          <div className="flex h-full min-h-32 flex-col items-center justify-center text-center p-6">
            <p className="text-xs font-semibold text-foreground">
              {isDe ? "Keine Projekte gefunden" : "No projects found"}
            </p>
          </div>
        )}
      </div>
    </article>
  );
}
