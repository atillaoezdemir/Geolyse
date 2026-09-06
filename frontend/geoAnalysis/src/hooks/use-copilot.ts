"use client";

import { createContext, useContext } from "react";
import type {
  CopilotActionResult,
  CopilotConversation,
  CopilotConversationDetail,
} from "@/api/types";
import type { CopilotScope, ScreenContextType } from "@/hooks/use-copilot-project-context";

export interface CopilotContextType {
  isOpen: boolean;
  isHistoryOpen: boolean;
  openDrawer: () => void;
  closeDrawer: () => void;
  toggleDrawer: () => void;
  toggleHistory: () => void;
  scope: CopilotScope;
  projectId: string | null;
  projectName: string | null;
  screenType: ScreenContextType;
  screenParam: string | null;
  screenTitle: string;
  composerText: string;
  setComposerText: (text: string) => void;
  askQuestion: (question: string, autoSend?: boolean) => void;
  activeConversationId: string | null;
  activeConversation: CopilotConversationDetail | null;
  conversations: CopilotConversation[];
  isLoading: boolean;
  isSending: boolean;
  error: string | null;
  sendMessage: (content: string) => Promise<void>;
  confirmAction: (actionId: string, token: string) => Promise<CopilotActionResult | null>;
  cancelAction: (actionId: string) => Promise<CopilotActionResult | null>;
  selectConversation: (id: string) => Promise<void>;
  deleteConversation: (id: string) => Promise<void>;
  updateConversationTitle: (id: string, title: string) => Promise<void>;
  refreshConversations: () => Promise<void>;
  startNewConversation: () => void;
  ensureConversation: (forceNew?: boolean) => Promise<string | null>;
}

export const CopilotContext = createContext<CopilotContextType | null>(null);

export function useCopilot(): CopilotContextType {
  const context = useContext(CopilotContext);
  if (!context) {
    throw new Error("useCopilot must be used within a CopilotProvider");
  }
  return context;
}
