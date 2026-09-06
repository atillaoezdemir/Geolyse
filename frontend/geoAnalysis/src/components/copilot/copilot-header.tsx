"use client";

import {
  Sparkles,
  History,
  Plus,
  X,
  Globe,
  FolderKanban,
  Maximize2,
  Minimize2,
  MessageSquare,
  Download,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { useCopilot } from "@/hooks/use-copilot";
import { cn } from "@/lib/utils";

interface CopilotHeaderProps {
  isExpanded?: boolean;
  onToggleExpand?: () => void;
}

export function CopilotHeader({ isExpanded = false, onToggleExpand }: CopilotHeaderProps) {
  const t = useTranslations("copilot");
  const {
    scope,
    projectName,
    projectId,
    screenType,
    activeConversation,
    isHistoryOpen,
    toggleHistory,
    closeDrawer,
    startNewConversation,
    isLoading,
  } = useCopilot();

  // Active conversation is the source of truth for scope display; falls back to route scope
  const isProjectScope = activeConversation
    ? Boolean(activeConversation.project_id)
    : scope === "project";

  const displayProjectName = projectName || projectId || "Project";

  const hasMessages = Boolean(activeConversation?.messages && activeConversation.messages.length > 0);

  const handleExportChat = () => {
    if (!activeConversation?.messages || activeConversation.messages.length === 0) {
      return;
    }

    const summary = activeConversation.summary || "Chat";
    const scopeLabel = isProjectScope ? `Project: ${displayProjectName}` : "Global Help";
    const dateStr = new Date().toLocaleString();
    const formattedMessages = activeConversation.messages
      .map((m) => `### ${m.role === "user" ? "User" : "GEObot"}:\n${m.content}\n`)
      .join("\n---\n");

    const markdown = `# GEObot Conversation: ${summary}
**Date**: ${dateStr}
**Scope**: ${scopeLabel}

---

${formattedMessages}`;

    const blob = new Blob([markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `geobot-chat-${activeConversation.id || "export"}.md`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-col border-b border-border bg-card/75 px-4 py-3 sm:px-5 sm:py-3.5 backdrop-blur-md gap-3">
      {/* Top row: Brand & Action controls */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="relative flex h-8 w-8 items-center justify-center rounded-xl bg-primary/10 text-primary ring-1 ring-primary/20 shadow-2xs">
            <Sparkles className="h-4 w-4 text-primary" />
            <span className="absolute -bottom-0.5 -right-0.5 flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
            </span>
          </div>
          <div className="flex flex-col">
            <div className="flex items-center gap-1.5">
              <h2 className="text-sm font-bold tracking-tight text-foreground">
                {t("title")}
              </h2>
              <span className="rounded-md bg-primary/10 px-1.5 py-0.2 text-[10px] font-semibold text-primary">
                AI
              </span>
            </div>
            <span className="text-[10px] font-medium text-muted-foreground/70">
              {t("status_online")}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-1">
          {onToggleExpand && (
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                onToggleExpand();
              }}
              title={isExpanded ? t("collapse_panel") : t("expand_panel")}
              className={cn(
                "flex h-8 w-8 items-center justify-center rounded-lg transition-all active:scale-90",
                isExpanded
                  ? "bg-primary/20 text-primary ring-1 ring-primary/40 shadow-xs"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground",
              )}
            >
              {isExpanded ? (
                <Minimize2 className="h-4 w-4" />
              ) : (
                <Maximize2 className="h-4 w-4" />
              )}
            </button>
          )}
          <button
            type="button"
            onClick={handleExportChat}
            disabled={!hasMessages}
            title={t("export_chat")}
            className="flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <Download className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={() => {
              startNewConversation();
              if (isHistoryOpen) toggleHistory();
            }}
            disabled={isLoading}
            title={t("new_conversation")}
            className="flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground disabled:opacity-50"
          >
            <Plus className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={toggleHistory}
            title={t("history")}
            className={cn(
              "flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground",
              isHistoryOpen && "bg-muted text-foreground ring-1 ring-border",
            )}
          >
            <History className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={closeDrawer}
            title={t("close")}
            className="flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Bottom row: Rich Scope card & Active Conversation summary */}
      <div className="flex items-center justify-between gap-2 overflow-hidden">
        {isProjectScope ? (
          <div
            className="flex items-center gap-2 rounded-xl border border-primary/25 bg-gradient-to-r from-primary/15 via-primary/5 to-transparent px-2.5 py-1.5 shadow-2xs shrink-0 max-w-[65%]"
            title={`Project: ${displayProjectName}`}
          >
            <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded-lg bg-primary/20 text-primary">
              <FolderKanban className="h-3.5 w-3.5" />
            </div>
            <div className="flex flex-col min-w-0">
              <span className="text-[9px] font-bold uppercase tracking-wider text-primary/80 leading-none">
                {t("project_scope_tag")}
              </span>
              <span className="text-xs font-semibold text-foreground truncate mt-0.5">
                {displayProjectName}
              </span>
            </div>
          </div>
        ) : (
          <div
            className="flex items-center gap-2 rounded-xl border border-emerald-500/25 bg-gradient-to-r from-emerald-500/15 via-emerald-500/5 to-transparent px-2.5 py-1.5 shadow-2xs shrink-0"
            title={t("scope_global")}
          >
            <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded-lg bg-emerald-500/20 text-emerald-600">
              <Globe className="h-3.5 w-3.5" />
            </div>
            <div className="flex flex-col min-w-0">
              <span className="text-[9px] font-bold uppercase tracking-wider text-emerald-600/80 leading-none">
                {t("global_scope_tag")}
              </span>
              <span className="text-xs font-semibold text-foreground truncate mt-0.5">
                {t("scope_global")}
              </span>
            </div>
          </div>
        )}

        <div
          className="flex min-w-0 items-center gap-1.5 rounded-lg border border-border/70 bg-muted/40 px-2 py-1 text-[11px] text-muted-foreground shadow-2xs"
          title={t(`screen_${screenType}`)}
        >
          <span className="text-[9px] font-bold uppercase tracking-wider text-muted-foreground/70">
            {t("current_screen")}
          </span>
          <span className="truncate font-medium text-foreground/90">{t(`screen_${screenType}`)}</span>
        </div>

        {activeConversation?.summary && (
          <div
            className="flex items-center gap-1.5 min-w-0 max-w-[40%] rounded-lg border border-border/70 bg-muted/40 px-2 py-1 text-[11px] text-muted-foreground shadow-2xs ml-auto"
            title={activeConversation.summary}
          >
            <MessageSquare className="h-3 w-3 shrink-0 text-muted-foreground/60" />
            <span className="truncate font-medium text-foreground/90">
              {activeConversation.summary}
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
