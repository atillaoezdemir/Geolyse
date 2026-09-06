"use client";

import { ArrowUpRight, Compass } from "lucide-react";
import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import type { CopilotNavigationAction } from "@/api/types";

interface CopilotNavigationActionsProps {
  actions: CopilotNavigationAction[];
}

export function CopilotNavigationActions({ actions }: CopilotNavigationActionsProps) {
  const router = useRouter();
  const t = useTranslations("copilot");

  if (!actions || actions.length === 0) return null;

  return (
    <div className="mt-3 flex flex-col gap-2 pt-1">
      <div className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground/80">
        <Compass className="h-3 w-3 text-primary" />
        <span>{t("navigation_actions_title")}</span>
      </div>

      <div className="flex flex-col gap-1.5">
        {actions.map((action) => (
          <button
            key={action.id}
            type="button"
            onClick={() => router.push(action.href)}
            title={action.label}
            className="group flex items-center justify-between gap-3 rounded-xl border border-border/80 bg-background/90 px-3.5 py-2.5 text-left transition-all hover:border-primary/50 hover:bg-muted/40 hover:shadow-2xs active:scale-[0.99]"
          >
            <div className="flex items-center gap-2.5 min-w-0">
              <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-md bg-primary/10 text-primary group-hover:bg-primary/20 transition-colors">
                <Compass className="h-3 w-3" />
              </span>
              <span className="text-xs font-medium text-foreground leading-snug line-clamp-2 text-left group-hover:text-primary transition-colors">
                {action.label}
              </span>
            </div>
            <ArrowUpRight className="h-4 w-4 shrink-0 text-muted-foreground transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:text-primary" />
          </button>
        ))}
      </div>
    </div>
  );
}
