"use client";

import { BookOpen, Database, Layers } from "lucide-react";
import { useTranslations } from "next-intl";
import type { CopilotSource } from "@/api/types";
import { cn } from "@/lib/utils";

interface CopilotSourceListProps {
  sources: CopilotSource[];
}

export function CopilotSourceList({ sources }: CopilotSourceListProps) {
  const t = useTranslations("copilot");

  if (!sources || sources.length === 0) return null;

  return (
    <div className="mt-3 pt-2.5 border-t border-border/50">
      {/* Section Header */}
      <div className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground/80 mb-2">
        <Layers className="h-3 w-3 text-primary/70" />
        <span>
          {t("sources_title")} ({sources.length})
        </span>
      </div>

      {/* Sources Badges */}
      <div className="flex flex-wrap items-center gap-1.5">
        {sources.map((source, index) => {
          const isHelp = source.type === "help_article";
          return (
            <div
              key={`${source.type}-${source.id || index}`}
              className={cn(
                "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition-all shadow-2xs hover:shadow-xs",
                isHelp
                  ? "border-blue-500/25 bg-blue-500/5 text-blue-900 dark:text-blue-200 hover:border-blue-500/40"
                  : "border-emerald-500/25 bg-emerald-500/5 text-emerald-900 dark:text-emerald-200 hover:border-emerald-500/40",
              )}
              title={source.title}
            >
              {isHelp ? (
                <BookOpen className="h-3 w-3 text-blue-500 shrink-0" />
              ) : (
                <Database className="h-3 w-3 text-emerald-500 shrink-0" />
              )}
              <span className="font-semibold opacity-90">
                {isHelp ? t("source_help") : t("source_project_data")}:
              </span>
              <span className="truncate max-w-[200px] sm:max-w-[260px] font-normal opacity-85">
                {source.title}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
