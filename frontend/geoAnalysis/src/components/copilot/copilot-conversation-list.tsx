"use client";

import { useState, useMemo } from "react";
import { FolderKanban, Globe, MessageSquare, Trash2, ArrowLeft, Pencil, Check, X, Search } from "lucide-react";
import { useTranslations } from "next-intl";
import { useCopilot } from "@/hooks/use-copilot";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { cn } from "@/lib/utils";
import type { CopilotConversation } from "@/api/types";

export function CopilotConversationList() {
  const t = useTranslations("copilot");
  const {
    conversations,
    activeConversationId,
    scope,
    projectId,
    selectConversation,
    deleteConversation,
    updateConversationTitle,
    toggleHistory,
  } = useCopilot();

  const [deleteTargetId, setDeleteTargetId] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editingTitle, setEditingTitle] = useState("");
  const [isSavingTitle, setIsSavingTitle] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  const filteredConversations = useMemo(() => {
    let list: CopilotConversation[];
    if (scope === "project" && projectId) {
      list = conversations.filter((conv) => conv.project_id === projectId);
    } else {
      // Global scope: only global conversations
      list = conversations.filter((conv) => !conv.project_id);
    }
    // Only display conversations that have had messages
    list = list.filter((conv) => Boolean(conv.last_message_at || conv.summary));
    const q = searchQuery.trim().toLowerCase();
    if (q) {
      list = list.filter((conv) => (conv.summary || "").toLowerCase().includes(q));
    }
    return list;
  }, [conversations, scope, projectId, searchQuery]);

  const handleDelete = async () => {
    if (!deleteTargetId) return;
    setIsDeleting(true);
    try {
      await deleteConversation(deleteTargetId);
      setDeleteTargetId(null);
    } finally {
      setIsDeleting(false);
    }
  };

  const startRenaming = (conv: CopilotConversation, e: React.MouseEvent) => {
    e.stopPropagation();
    setEditingId(conv.id);
    setEditingTitle(conv.summary || (conv.project_id ? t("default_project_chat") : t("default_global_chat")));
  };

  const handleSaveTitle = async (convId: string, e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const trimmed = editingTitle.trim();
    if (!trimmed || isSavingTitle) return;
    setIsSavingTitle(true);
    try {
      await updateConversationTitle(convId, trimmed);
      setEditingId(null);
    } finally {
      setIsSavingTitle(false);
    }
  };

  return (
    <div className="flex h-full flex-col bg-card">
      <div className="flex items-center gap-2 border-b border-border p-4">
        <button
          type="button"
          onClick={toggleHistory}
          className="flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" />
        </button>
        <h3 className="text-sm font-semibold text-foreground">
          {t("history_title")}
        </h3>
      </div>

      {/* Sticky search input */}
      <div className="sticky top-0 z-10 border-b border-border/60 bg-card px-3 py-2.5">
        <div className="relative flex items-center">
          <Search className="absolute left-2.5 h-3.5 w-3.5 text-muted-foreground pointer-events-none" />
          <input
            type="text"
            placeholder={t("history_search_placeholder")}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full rounded-lg border border-border bg-background py-1.5 pl-8 pr-7 text-xs text-foreground placeholder:text-muted-foreground focus:border-primary focus:outline-hidden focus:ring-1 focus:ring-primary transition-colors"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => setSearchQuery("")}
              className="absolute right-2 flex h-4 w-4 items-center justify-center rounded text-muted-foreground hover:text-foreground transition-colors"
              title="Clear search"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {filteredConversations.length === 0 ? (
          <div className="flex flex-col items-center justify-center p-8 text-center text-muted-foreground">
            <MessageSquare className="h-8 w-8 stroke-1 text-muted-foreground/50 mb-2" />
            <p className="text-xs">{t("history_empty")}</p>
          </div>
        ) : (
          filteredConversations.map((conv) => {
            const isActive = conv.id === activeConversationId;
            const isProject = Boolean(conv.project_id);
            const isEditingThis = editingId === conv.id;
            const dateStr = conv.last_message_at
              ? new Date(conv.last_message_at).toLocaleDateString(undefined, {
                  month: "short",
                  day: "numeric",
                  hour: "2-digit",
                  minute: "2-digit",
                })
              : new Date(conv.created_at).toLocaleDateString();

            return (
              <div
                key={conv.id}
                className={cn(
                  "group relative flex items-center justify-between rounded-xl border border-border/70 p-3 text-left transition-all hover:border-primary/40 hover:bg-muted/40",
                  isActive && "border-primary/60 bg-primary/5 ring-1 ring-primary/20",
                )}
              >
                {isEditingThis ? (
                  <form
                    onSubmit={(e) => handleSaveTitle(conv.id, e)}
                    className="flex items-center gap-1.5 w-full"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <input
                      type="text"
                      value={editingTitle}
                      onChange={(e) => setEditingTitle(e.target.value)}
                      autoFocus
                      disabled={isSavingTitle}
                      className="flex-1 rounded-md border border-primary/60 bg-background px-2 py-1 text-xs text-foreground focus:outline-hidden focus:ring-1 focus:ring-primary"
                      placeholder={t("rename_placeholder")}
                      maxLength={100}
                      onKeyDown={(e) => {
                        if (e.key === "Escape") setEditingId(null);
                      }}
                    />
                    <button
                      type="submit"
                      disabled={isSavingTitle || !editingTitle.trim()}
                      className="flex h-7 w-7 items-center justify-center rounded-lg text-primary hover:bg-primary/10 transition-colors"
                      title={t("save_rename")}
                    >
                      <Check className="h-3.5 w-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setEditingId(null)}
                      disabled={isSavingTitle}
                      className="flex h-7 w-7 items-center justify-center rounded-lg text-muted-foreground hover:bg-muted transition-colors"
                      title={t("cancel_rename")}
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  </form>
                ) : (
                  <>
                    <button
                      type="button"
                      onClick={() => {
                        selectConversation(conv.id);
                        toggleHistory();
                      }}
                      className="flex-1 overflow-hidden pr-2 text-left"
                    >
                      <div className="flex items-center gap-1.5 text-xs font-medium text-foreground">
                        {isProject ? (
                          <FolderKanban className="h-3 w-3 text-primary shrink-0" />
                        ) : (
                          <Globe className="h-3 w-3 text-emerald-500 shrink-0" />
                        )}
                        <span className="truncate">
                          {conv.summary ||
                            (isProject ? t("default_project_chat") : t("default_global_chat"))}
                        </span>
                      </div>
                      <div className="mt-1 flex items-center gap-2 text-[11px] text-muted-foreground">
                        <span>{dateStr}</span>
                        <span>•</span>
                        <span className="uppercase text-[10px] tracking-wide font-mono">
                          {conv.locale}
                        </span>
                      </div>
                    </button>

                    <div className="flex items-center gap-0.5 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button
                        type="button"
                        onClick={(e) => startRenaming(conv, e)}
                        title={t("history_rename")}
                        className="flex h-7 w-7 items-center justify-center rounded-lg text-muted-foreground transition-all hover:bg-primary/10 hover:text-primary"
                      >
                        <Pencil className="h-3.5 w-3.5" />
                      </button>

                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          setDeleteTargetId(conv.id);
                        }}
                        title={t("history_delete")}
                        className="flex h-7 w-7 items-center justify-center rounded-lg text-muted-foreground transition-all hover:bg-destructive/10 hover:text-destructive"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </>
                )}
              </div>
            );
          })
        )}
      </div>

      <ConfirmDialog
        isOpen={Boolean(deleteTargetId)}
        onClose={() => setDeleteTargetId(null)}
        onConfirm={handleDelete}
        isLoading={isDeleting}
        title={t("history_delete_confirm_title")}
        description={t("history_delete_confirm_desc")}
        confirmLabel={t("history_delete")}
        tone="danger"
      />
    </div>
  );
}

