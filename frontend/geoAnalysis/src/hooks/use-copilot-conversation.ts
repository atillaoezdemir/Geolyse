"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import { useTranslations } from "next-intl";
import {
  createCopilotConversation,
  getCopilotConversation,
  sendCopilotMessage,
  confirmCopilotAction,
  cancelCopilotAction,
  deleteCopilotConversation,
  listCopilotConversations,
  updateCopilotConversation,
} from "@/api/copilot";
import type {
  CopilotActionResult,
  CopilotActionStatus,
  CopilotConversation,
  CopilotConversationDetail,
  CopilotMessage,
} from "@/api/types";
import { useCopilotProjectContext } from "@/hooks/use-copilot-project-context";
import { invalidateResources } from "@/hooks/use-resource";

export function useCopilotConversation() {
  const t = useTranslations("copilot");
  const { locale, scope, projectId, projectName, screenType, screenParam, screenTitle } =
    useCopilotProjectContext();

  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [activeConversation, setActiveConversation] = useState<CopilotConversationDetail | null>(null);
  const [conversations, setConversations] = useState<CopilotConversation[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isSending, setIsSending] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Monotonic request counter to prevent out-of-order responses from updating state
  const loadRequestIdRef = useRef<number>(0);

  // Track previous scope & projectId to detect transitions
  const prevContextRef = useRef<{ scope: string; projectId: string | null }>({
    scope,
    projectId,
  });

  // Load conversation list
  const refreshConversations = useCallback(async () => {
    try {
      const list = await listCopilotConversations(50);
      setConversations(list);
    } catch {
      // Non-critical, conversation list can fail gracefully
    }
  }, []);

  // Ensure active conversation for current scope
  const ensureConversation = useCallback(
    async (forceNew = false): Promise<string | null> => {
      const currentRequestId = ++loadRequestIdRef.current;
      setIsLoading(true);
      setError(null);
      try {
        if (!forceNew && activeConversationId) {
          try {
            const detail = await getCopilotConversation(activeConversationId);
            if (loadRequestIdRef.current !== currentRequestId) return null;
            const convProjectId = detail.project_id || null;
            const targetProjectId = projectId || null;
            if (convProjectId === targetProjectId) {
              setActiveConversation(detail);
              setIsLoading(false);
              return activeConversationId;
            }
          } catch {
            // Failed to fetch or invalid; fall through to create new matching current scope
          }
        }

        // Create new conversation matching current scope
        const newConv = await createCopilotConversation(projectId, locale);
        if (loadRequestIdRef.current !== currentRequestId) return null;
        setActiveConversationId(newConv.id);
        const detail: CopilotConversationDetail = {
          ...newConv,
          messages: [],
        };
        setActiveConversation(detail);
        refreshConversations();
        setIsLoading(false);
        return newConv.id;
      } catch (err: unknown) {
        if (loadRequestIdRef.current !== currentRequestId) return null;
        const msg = err instanceof Error ? err.message : t("error_init_conversation");
        setError(msg);
        setIsLoading(false);
        return null;
      }
    },
    [activeConversationId, projectId, locale, refreshConversations, t],
  );

  // Switch context if project or scope changed
  useEffect(() => {
    const prev = prevContextRef.current;
    if (prev.scope !== scope || prev.projectId !== projectId) {
      prevContextRef.current = { scope, projectId };
      // Invalidate in-flight loads
      loadRequestIdRef.current += 1;
      // Scope transition: reset active conversation
      setActiveConversationId(null);
      setActiveConversation(null);
      setError(null);
    }
  }, [scope, projectId]);

  // Select a specific conversation from history
  const selectConversation = useCallback(
    async (conversationId: string) => {
      const currentRequestId = ++loadRequestIdRef.current;
      setIsLoading(true);
      setError(null);
      try {
        const detail = await getCopilotConversation(conversationId);
        if (loadRequestIdRef.current !== currentRequestId) return;

        const convProjectId = detail.project_id || null;
        const targetProjectId = projectId || null;

        // Guard against selecting conversations outside current scope:
        // In project scope: can only select conversations belonging strictly to this project.
        if (scope === "project" && convProjectId !== targetProjectId) {
          setError(t("error_scope_project_mismatch"));
          return;
        }
        // In global scope: can only select global conversations (project_id === null).
        if (scope === "global" && convProjectId !== null) {
          setError(t("error_scope_global_mismatch"));
          return;
        }

        setActiveConversationId(detail.id);
        setActiveConversation(detail);
      } catch (err: unknown) {
        if (loadRequestIdRef.current === currentRequestId) {
          setError(err instanceof Error ? err.message : t("error_title"));
        }
      } finally {
        if (loadRequestIdRef.current === currentRequestId) {
          setIsLoading(false);
        }
      }
    },
    [scope, projectId, t],
  );

  // Delete conversation
  const removeConversation = useCallback(
    async (conversationId: string) => {
      try {
        await deleteCopilotConversation(conversationId);
        setConversations((prev) => prev.filter((c) => c.id !== conversationId));
        if (activeConversationId === conversationId) {
          setActiveConversationId(null);
          setActiveConversation(null);
        }
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : t("error_title"));
      }
    },
    [activeConversationId, t],
  );

  // Send message with optimistic update
  const sendMessage = useCallback(
    async (content: string) => {
      const trimmed = content.trim();
      if (!trimmed || isSending) return;

      if (trimmed.length > 4000) {
        setError(t("error_message_too_long"));
        return;
      }

      setIsSending(true);
      setError(null);

      const targetProjectId = projectId || null;
      const currentConvProjectId = activeConversation?.project_id || null;

      // 1. Ensure conversation exists and matches current route project scope
      let convId = activeConversationId;
      if (!convId || currentConvProjectId !== targetProjectId) {
        convId = await ensureConversation(true);
        if (!convId) {
          setIsSending(false);
          return;
        }
      }

      // 2. Create optimistic user message
      const optimisticId = `optimistic-${Date.now()}`;
      const optimisticUserMsg: CopilotMessage = {
        id: optimisticId,
        role: "user",
        content: trimmed,
        sources: [],
        actions: [],
        suggested_prompts: [],
        input_tokens: 0,
        output_tokens: 0,
        total_tokens: 0,
        created_at: new Date().toISOString(),
      };

      setActiveConversation((prev) => {
        if (!prev || prev.id !== convId || (prev.project_id || null) !== targetProjectId) return prev;
        return {
          ...prev,
          messages: [...prev.messages, optimisticUserMsg],
        };
      });

      // 3. Send to API
      try {
        const assistantMsg = await sendCopilotMessage(convId, trimmed, {
          screen_type: screenType,
          screen_title: screenTitle,
          screen_param: screenParam,
          project_name: projectName,
        });
        // Hardening: verify active conversation is still this conversation AND matches current project
        setActiveConversation((prev) => {
          if (!prev || prev.id !== convId || (prev.project_id || null) !== targetProjectId) return prev;
          return {
            ...prev,
            messages: [...prev.messages, assistantMsg],
          };
        });
        refreshConversations();
      } catch (err: unknown) {
        // Do not leave a message in the UI that the API did not persist.
        setActiveConversation((prev) => {
          if (!prev || prev.id !== convId || (prev.project_id || null) !== targetProjectId) return prev;
          return {
            ...prev,
            messages: prev.messages.filter((message) => message.id !== optimisticId),
          };
        });
        setError(err instanceof Error ? err.message : t("error_send_message"));
      } finally {
        setIsSending(false);
      }
    },
    [
      activeConversationId,
      activeConversation,
      projectId,
      projectName,
      screenParam,
      screenTitle,
      screenType,
      isSending,
      ensureConversation,
      refreshConversations,
      t,
    ],
  );

  // Confirm pending action
  const confirmAction = useCallback(
    async (actionId: string, confirmationToken: string): Promise<CopilotActionResult | null> => {
      const targetProjectId = projectId || null;
      setError(null);

      // Optimistically set action status to "confirmed" (in-progress execution)
      setActiveConversation((prev) => {
        if (!prev || (prev.project_id || null) !== targetProjectId) return prev;
        const updatedMessages = prev.messages.map((msg) => {
          if (msg.pending_action && msg.pending_action.id === actionId) {
            return {
              ...msg,
              pending_action: {
                ...msg.pending_action,
                status: "confirmed" as const,
              },
            };
          }
          return msg;
        });
        return { ...prev, messages: updatedMessages };
      });

      try {
        const result = await confirmCopilotAction(actionId, confirmationToken);
        const finalStatus = (result.status as CopilotActionStatus) || "succeeded";

        // Mark pending action with final status (e.g. "succeeded")
        setActiveConversation((prev) => {
          if (!prev || (prev.project_id || null) !== targetProjectId) return prev;
          const updatedMessages = prev.messages.map((msg) => {
            if (msg.pending_action && msg.pending_action.id === actionId) {
              return {
                ...msg,
                pending_action: {
                  ...msg.pending_action,
                  status: finalStatus,
                },
              };
            }
            return msg;
          });
          return { ...prev, messages: updatedMessages };
        });

        // Trigger project resource invalidation and refresh
        if (finalStatus === "succeeded") {
          invalidateResources({ prefix: "project-" });
          if (typeof window !== "undefined") {
            window.dispatchEvent(
              new CustomEvent("geolyse:project-updated", { detail: { projectId } }),
            );
            window.dispatchEvent(
              new CustomEvent("geolyse:pipeline-run-created", { detail: { projectId } }),
            );
          }
        }

        return result;
      } catch (err: unknown) {
        // Mark pending action as failed
        setActiveConversation((prev) => {
          if (!prev || (prev.project_id || null) !== targetProjectId) return prev;
          const updatedMessages = prev.messages.map((msg) => {
            if (msg.pending_action && msg.pending_action.id === actionId) {
              return {
                ...msg,
                pending_action: {
                  ...msg.pending_action,
                  status: "failed" as const,
                },
              };
            }
            return msg;
          });
          return { ...prev, messages: updatedMessages };
        });
        setError(err instanceof Error ? err.message : t("error_action_confirm"));
        return null;
      }
    },
    [projectId, t],
  );

  // Cancel pending action
  const cancelAction = useCallback(
    async (actionId: string): Promise<CopilotActionResult | null> => {
      const targetProjectId = projectId || null;
      setError(null);
      try {
        const result = await cancelCopilotAction(actionId);
        setActiveConversation((prev) => {
          if (!prev || (prev.project_id || null) !== targetProjectId) return prev;
          const updatedMessages = prev.messages.map((msg) => {
            if (msg.pending_action && msg.pending_action.id === actionId) {
              return {
                ...msg,
                pending_action: {
                  ...msg.pending_action,
                  status: "cancelled" as const,
                },
              };
            }
            return msg;
          });
          return { ...prev, messages: updatedMessages };
        });
        return result;
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : t("error_action_cancel"));
        return null;
      }
    },
    [projectId, t],
  );

  // Update conversation title / summary
  const updateConversationTitle = useCallback(
    async (conversationId: string, newTitle: string) => {
      const trimmed = newTitle.trim();
      if (!trimmed) return;
      try {
        const updated = await updateCopilotConversation(conversationId, trimmed);
        setConversations((prev) =>
          prev.map((c) => (c.id === conversationId ? { ...c, summary: updated.summary } : c)),
        );
        setActiveConversation((prev) =>
          prev && prev.id === conversationId ? { ...prev, summary: updated.summary } : prev,
        );
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : "Failed to update conversation title");
      }
    },
    [],
  );

  // Start a fresh new conversation without creating empty DB record prematurely
  const startNewConversation = useCallback(() => {
    setActiveConversationId(null);
    setActiveConversation(null);
    setError(null);
  }, []);

  return {
    locale,
    scope,
    projectId,
    projectName,
    activeConversationId,
    activeConversation,
    conversations,
    isLoading,
    isSending,
    error,
    ensureConversation,
    refreshConversations,
    selectConversation,
    removeConversation,
    sendMessage,
    updateConversationTitle,
    confirmAction,
    cancelAction,
    startNewConversation,
  };
}
