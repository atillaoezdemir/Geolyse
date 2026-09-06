import { apiJson } from "@/api/client";
import type {
  CopilotActionResult,
  CopilotConversation,
  CopilotConversationCreateInput,
  CopilotConversationDetail,
  CopilotMessage,
  CopilotMessageCreateInput,
  CopilotPageContext,
} from "@/api/types";

export function createCopilotConversation(
  projectId?: string | null,
  locale: string = "en",
): Promise<CopilotConversation> {
  const payload: CopilotConversationCreateInput = {
    project_id: projectId ?? null,
    locale,
  };
  return apiJson<CopilotConversation>("/copilot/conversations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function listCopilotConversations(limit: number = 50): Promise<CopilotConversation[]> {
  const params = new URLSearchParams({ limit: String(limit) });
  return apiJson<CopilotConversation[]>(`/copilot/conversations?${params.toString()}`);
}

export function getCopilotConversation(conversationId: string): Promise<CopilotConversationDetail> {
  return apiJson<CopilotConversationDetail>(`/copilot/conversations/${conversationId}`);
}

export function deleteCopilotConversation(conversationId: string): Promise<void> {
  return apiJson<void>(`/copilot/conversations/${conversationId}`, {
    method: "DELETE",
  });
}

export function updateCopilotConversation(
  conversationId: string,
  summary: string,
): Promise<CopilotConversation> {
  return apiJson<CopilotConversation>(`/copilot/conversations/${conversationId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ summary }),
  });
}

export function sendCopilotMessage(
  conversationId: string,
  content: string,
  pageContext?: CopilotPageContext,
): Promise<CopilotMessage> {
  const payload: CopilotMessageCreateInput = {
    content,
    ...(pageContext ? { page_context: pageContext } : {}),
  };
  return apiJson<CopilotMessage>(`/copilot/conversations/${conversationId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function confirmCopilotAction(
  actionId: string,
  confirmationToken: string,
): Promise<CopilotActionResult> {
  return apiJson<CopilotActionResult>(`/copilot/pending-actions/${actionId}/confirm`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ confirmation_token: confirmationToken }),
  });
}

export function cancelCopilotAction(actionId: string): Promise<CopilotActionResult> {
  return apiJson<CopilotActionResult>(`/copilot/pending-actions/${actionId}/cancel`, {
    method: "POST",
  });
}
