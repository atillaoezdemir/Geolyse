"use client";

import { useState, useCallback, useMemo, ReactNode } from "react";
import { CopilotContext, type CopilotContextType } from "@/hooks/use-copilot";
import { useCopilotConversation } from "@/hooks/use-copilot-conversation";
import { useCopilotProjectContext } from "@/hooks/use-copilot-project-context";
import { CopilotDrawer } from "./copilot-drawer";

interface CopilotProviderProps {
  children: ReactNode;
  initialOpen?: boolean;
}

export function CopilotProvider({ children, initialOpen = false }: CopilotProviderProps) {
  const [isOpen, setIsOpen] = useState(initialOpen);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [composerText, setComposerText] = useState("");

  const { screenType, screenParam, screenTitle } = useCopilotProjectContext();
  const conversationState = useCopilotConversation();

  const openDrawer = useCallback(() => setIsOpen(true), []);
  const closeDrawer = useCallback(() => {
    setIsOpen(false);
    setIsHistoryOpen(false);
  }, []);
  const toggleDrawer = useCallback(() => setIsOpen((prev) => !prev), []);
  const toggleHistory = useCallback(() => {
    setIsHistoryOpen((prev) => {
      const next = !prev;
      if (next) {
        conversationState.refreshConversations();
      }
      return next;
    });
  }, [conversationState]);

  const askQuestion = useCallback(
    (question: string, autoSend = true) => {
      setIsOpen(true);
      if (autoSend) {
        conversationState.sendMessage(question);
      } else {
        setComposerText(question);
      }
    },
    [conversationState],
  );

  const value: CopilotContextType = useMemo(
    () => ({
      isOpen,
      isHistoryOpen,
      openDrawer,
      closeDrawer,
      toggleDrawer,
      toggleHistory,
      scope: conversationState.scope,
      projectId: conversationState.projectId,
      projectName: conversationState.projectName,
      screenType,
      screenParam,
      screenTitle,
      composerText,
      setComposerText,
      askQuestion,
      activeConversationId: conversationState.activeConversationId,
      activeConversation: conversationState.activeConversation,
      conversations: conversationState.conversations,
      isLoading: conversationState.isLoading,
      isSending: conversationState.isSending,
      error: conversationState.error,
      sendMessage: conversationState.sendMessage,
      confirmAction: conversationState.confirmAction,
      cancelAction: conversationState.cancelAction,
      selectConversation: conversationState.selectConversation,
      deleteConversation: conversationState.removeConversation,
      updateConversationTitle: conversationState.updateConversationTitle,
      refreshConversations: conversationState.refreshConversations,
      startNewConversation: conversationState.startNewConversation,
      ensureConversation: conversationState.ensureConversation,
    }),
    [
      isOpen,
      isHistoryOpen,
      openDrawer,
      closeDrawer,
      toggleDrawer,
      toggleHistory,
      conversationState,
      screenType,
      screenParam,
      screenTitle,
      composerText,
      askQuestion,
    ],
  );

  return (
    <CopilotContext.Provider value={value}>
      {children}
      <CopilotDrawer />
    </CopilotContext.Provider>
  );
}
