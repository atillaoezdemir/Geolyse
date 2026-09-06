"use client";

import { useEffect, useMemo, useRef } from "react";
import { useTranslations } from "next-intl";
import { useCopilot } from "@/hooks/use-copilot";
import { CopilotMessageBubble, CopilotTypingBubble } from "./copilot-message-bubble";
import { CopilotEmptyState } from "./copilot-empty-state";
import { CopilotErrorState } from "./copilot-error-state";
import { Loader2 } from "lucide-react";

export function CopilotMessageList() {
  const t = useTranslations("copilot");
  const { activeConversation, isLoading, isSending, error, ensureConversation } = useCopilot();
  const bottomRef = useRef<HTMLDivElement>(null);

  const messages = useMemo(() => activeConversation?.messages || [], [activeConversation?.messages]);

  const latestAssistantId = useMemo(() => {
    for (let i = messages.length - 1; i >= 0; i--) {
      if (messages[i].role === "assistant") {
        return messages[i].id;
      }
    }
    return null;
  }, [messages]);

  // Scroll to bottom when new messages arrive or when sending starts
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, isSending]);

  if (isLoading && messages.length === 0) {
    return (
      <div className="flex h-full flex-col items-center justify-center p-8 text-muted-foreground">
        <Loader2 className="h-6 w-6 animate-spin text-primary mb-2" />
        <span className="text-xs">{t("loading_conversation")}</span>
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-4">
      {error && <CopilotErrorState message={error} onRetry={() => ensureConversation()} />}

      {messages.length === 0 ? (
        <CopilotEmptyState />
      ) : (
        messages.map((message) => (
          <CopilotMessageBubble
            key={message.id}
            message={message}
            isLatestAssistant={message.id === latestAssistantId}
          />
        ))
      )}

      {isSending && <CopilotTypingBubble />}

      <div ref={bottomRef} className="h-px" />
    </div>
  );
}
