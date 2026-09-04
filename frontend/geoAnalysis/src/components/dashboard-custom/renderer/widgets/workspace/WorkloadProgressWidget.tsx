"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { BarChart3 } from "lucide-react";
import { WorkspaceContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function WorkloadProgressWidget({ context }: { context: WorkspaceContextData }) {
  const { overview, locale } = context;
  const isDe = locale === "de";
  const projects = useMemo(() => {
    return [...overview.projects].sort(
      (a, b) => b.high_priority_actions - a.high_priority_actions || b.open_actions - a.open_actions,
    );
  }, [overview.projects]);

  const highestWorkload = Math.max(...projects.map((p) => p.open_actions), 1);

  return (
    <article className="h-full w-full overflow-hidden flex flex-col">
      <div className="flex flex-wrap items-start justify-between gap-3 p-4 pb-3 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-8 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <BarChart3 size={16} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Projekt-Arbeitslast & Aufgaben" : "Project Workload & Actions"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe ? "Offene Handlungsempfehlungen nach Dringlichkeit" : "Open recommendations and priority actions"}
            </p>
          </div>
        </div>
        <span className="rounded-full bg-primary/10 px-2.5 py-0.5 text-xs font-semibold text-primary">
          {projects.length} {isDe ? "Projekte" : "Projects"}
        </span>
      </div>

      <div className="flex-1 min-h-0 h-full overflow-y-auto border-t bg-muted/[0.08] p-4">
        {projects.length > 0 ? (
          <div className="grid gap-2.5 grid-cols-1 md:grid-cols-2 auto-rows-fr">
            {projects.map((project) => {
              const width = project.open_actions
                ? Math.max((project.open_actions / highestWorkload) * 100, 7)
                : 0;
              return (
                <Link
                  href={`/${locale}/projects/${project.project.id}/overview`}
                  key={project.project.id}
                  className="group flex flex-col justify-between rounded-xl p-3 transition hover:bg-card/90 hover:border-primary/50 hover:shadow-xs bg-card border border-border/60 min-w-0"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <p className="truncate text-xs font-bold text-foreground group-hover:text-primary transition-colors">
                        {project.project.name}
                      </p>
                      {project.high_priority_actions > 0 ? (
                        <span className="rounded-full bg-destructive/10 px-2 py-0.5 text-[9px] font-bold uppercase tracking-wide text-destructive shrink-0">
                          {project.high_priority_actions} {isDe ? "Dringend" : "Urgent"}
                        </span>
                      ) : null}
                    </div>
                    <div className="mt-2.5 h-1.5 overflow-hidden rounded-full bg-muted">
                      <div
                        className={cn(
                          "h-full rounded-full transition-all duration-700",
                          project.high_priority_actions ? "bg-destructive" : "bg-primary",
                        )}
                        style={{ width: `${width}%` }}
                      />
                    </div>
                  </div>

                  <div className="mt-2.5 pt-2 border-t border-border/40 flex items-center justify-between text-[10px] text-muted-foreground">
                    <span className="font-mono">{project.project.domain}</span>
                    <span
                      className={cn(
                        "font-bold text-xs tabular-nums",
                        project.high_priority_actions ? "text-destructive" : "text-foreground",
                      )}
                    >
                      {project.open_actions} {isDe ? "Aufgaben" : "actions"}
                    </span>
                  </div>
                </Link>
              );
            })}
          </div>
        ) : (
          <p className="text-center text-xs text-muted-foreground py-6">
            {isDe ? "Keine Projekte vorhanden." : "No projects found."}
          </p>
        )}
      </div>
    </article>
  );
}
