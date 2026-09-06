"use client";

import { Lightbulb, Sparkles, TrendingUp } from "lucide-react";
import { useTranslations } from "next-intl";
import { useCopilot } from "@/hooks/use-copilot";

export function CopilotEmptyState() {
  const t = useTranslations("copilot");
  const { scope, projectName, sendMessage, isSending, screenType, screenTitle } = useCopilot();

  const isProject = scope === "project";

  const starterPrompts = (() => {
    switch (screenType) {
      case "keywords":
        return [
          "What are the main keyword content gaps?",
          "Which terms have highest AI engine visibility?",
          "How to optimize for Perplexity & ChatGPT?",
        ];
      case "research_page":
        return [
          "Summarize this page's audit signals",
          "Why is this page's score at its current level?",
          "How can I improve evidence & citations here?",
        ];
      case "recommendations":
        return [
          "Which recommendations have the highest impact?",
          "Show quick wins for this project",
          "Explain how tasks affect our GEO score",
        ];
      case "benchmarks":
        return [
          "Compare our standing against cluster competitors",
          "Where does our university lag behind?",
          "Explain the curriculum matrix",
        ];
      case "history":
        return [
          "Explain the score trend across runs",
          "What caused the recent score shift?",
          "How often should analysis be rerun?",
        ];
      default:
        return isProject
          ? [
              t("starter_project_1"),
              t("starter_project_2"),
              t("starter_project_3"),
              t("starter_project_4"),
            ]
          : [
              t("starter_global_1"),
              t("starter_global_2"),
              t("starter_global_3"),
              t("starter_global_4"),
            ];
    }
  })();

  return (
    <div className="flex flex-col items-center justify-center p-6 text-center h-full">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-primary/10 text-primary ring-1 ring-primary/20 shadow-xs mb-3.5">
        {isProject ? <TrendingUp className="h-6 w-6" /> : <Sparkles className="h-6 w-6" />}
      </div>

      {screenTitle && screenType && screenType !== "general" && (
        <div className="mb-2 inline-flex items-center gap-1.5 rounded-full border border-primary/20 bg-primary/10 px-2.5 py-0.5 text-[10px] font-semibold text-primary">
          <Sparkles className="h-2.5 w-2.5" />
          <span>{screenTitle}</span>
        </div>
      )}

      <h3 className="text-sm font-semibold text-foreground tracking-tight">
        {isProject
          ? t("empty_project_title", { name: projectName || "Project" })
          : t("empty_global_title")}
      </h3>

      <p className="mt-1.5 max-w-[320px] text-xs text-muted-foreground leading-relaxed">
        {isProject ? t("empty_project_desc") : t("empty_global_desc")}
      </p>

      {/* Suggested Starter Cards */}
      <div className="mt-6 flex flex-col gap-2 w-full max-w-[340px]">
        {starterPrompts.map((prompt, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => sendMessage(prompt)}
            disabled={isSending}
            className="flex items-center gap-2.5 rounded-xl border border-border/80 bg-background/80 px-3.5 py-2.5 text-left text-xs font-medium text-foreground transition-all hover:border-primary/50 hover:bg-muted/40 hover:shadow-2xs active:scale-[0.99] disabled:opacity-50"
          >
            <Lightbulb className="h-3.5 w-3.5 shrink-0 text-amber-500" />
            <span className="truncate">{prompt}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
