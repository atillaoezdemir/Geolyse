import { act, renderHook } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type {
  CopilotActionResult,
  CopilotConversation,
  CopilotConversationDetail,
  CopilotMessage,
} from "@/api/types";
import { useCopilotConversation } from "./use-copilot-conversation";

const mocks = vi.hoisted(() => ({
  projectContext: {
    locale: "en",
    scope: "project" as "project" | "global",
    projectId: "proj-a" as string | null,
    projectName: "Project A",
    screenType: "overview" as const,
    screenParam: null as string | null,
    screenTitle: "Project Overview",
  },
  createCopilotConversation: vi.fn(),
  getCopilotConversation: vi.fn(),
  sendCopilotMessage: vi.fn(),
  confirmCopilotAction: vi.fn(),
  cancelCopilotAction: vi.fn(),
  deleteCopilotConversation: vi.fn(),
  listCopilotConversations: vi.fn(),
  updateCopilotConversation: vi.fn(),
  invalidateResources: vi.fn(),
}));

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string) => key,
}));

vi.mock("@/hooks/use-copilot-project-context", () => ({
  useCopilotProjectContext: () => mocks.projectContext,
}));

vi.mock("@/hooks/use-resource", () => ({
  invalidateResources: (...args: unknown[]) => mocks.invalidateResources(...args),
}));

vi.mock("@/api/copilot", () => ({
  createCopilotConversation: (...args: unknown[]) => mocks.createCopilotConversation(...args),
  getCopilotConversation: (...args: unknown[]) => mocks.getCopilotConversation(...args),
  sendCopilotMessage: (...args: unknown[]) => mocks.sendCopilotMessage(...args),
  confirmCopilotAction: (...args: unknown[]) => mocks.confirmCopilotAction(...args),
  cancelCopilotAction: (...args: unknown[]) => mocks.cancelCopilotAction(...args),
  deleteCopilotConversation: (...args: unknown[]) => mocks.deleteCopilotConversation(...args),
  listCopilotConversations: (...args: unknown[]) => mocks.listCopilotConversations(...args),
  updateCopilotConversation: (...args: unknown[]) => mocks.updateCopilotConversation(...args),
}));

describe("useCopilotConversation Hook", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mocks.projectContext = {
      locale: "en",
      scope: "project",
      projectId: "proj-a",
      projectName: "Project A",
      screenType: "overview",
      screenParam: null,
      screenTitle: "Project Overview",
    };
    mocks.listCopilotConversations.mockResolvedValue([]);
  });

  it("creates a conversation matching current project scope", async () => {
    const createdConv: CopilotConversation = {
      id: "conv-1",
      project_id: "proj-a",
      locale: "en",
      summary: "Test Summary",
      last_message_at: null,
      expires_at: new Date(Date.now() + 86400000).toISOString(),
      created_at: new Date().toISOString(),
    };
    mocks.createCopilotConversation.mockResolvedValue(createdConv);

    const { result } = renderHook(() => useCopilotConversation());

    let convId: string | null = null;
    await act(async () => {
      convId = await result.current.ensureConversation();
    });

    expect(convId).toBe("conv-1");
    expect(mocks.createCopilotConversation).toHaveBeenCalledWith("proj-a", "en");
    expect(result.current.activeConversationId).toBe("conv-1");
    expect(result.current.activeConversation?.id).toBe("conv-1");
  });

  it("resets active conversation when transitioning from Project A to Project B", async () => {
    const convA: CopilotConversation = {
      id: "conv-a",
      project_id: "proj-a",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
    };
    mocks.createCopilotConversation.mockResolvedValue(convA);

    const { result, rerender } = renderHook(() => useCopilotConversation());

    await act(async () => {
      await result.current.ensureConversation();
    });
    expect(result.current.activeConversationId).toBe("conv-a");

    // Transition to Project B
    mocks.projectContext = {
      locale: "en",
      scope: "project",
      projectId: "proj-b",
      projectName: "Project B",
      screenType: "overview",
      screenParam: null,
      screenTitle: "Project Overview",
    };
    rerender();

    expect(result.current.activeConversationId).toBeNull();
    expect(result.current.activeConversation).toBeNull();
  });

  it("prevents stale message from Project A polluting Project B conversation (race condition)", async () => {
    const convA: CopilotConversation = {
      id: "conv-a",
      project_id: "proj-a",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
    };
    mocks.createCopilotConversation.mockResolvedValue(convA);

    let resolveMessagePromise!: (val: CopilotMessage) => void;
    const messagePromise = new Promise<CopilotMessage>((resolve) => {
      resolveMessagePromise = resolve;
    });
    mocks.sendCopilotMessage.mockReturnValue(messagePromise);

    const { result, rerender } = renderHook(() => useCopilotConversation());

    await act(async () => {
      await result.current.ensureConversation();
    });

    // Start sending message in Project A
    let sendPromise: Promise<void>;
    act(() => {
      sendPromise = result.current.sendMessage("Message in Project A");
    });

    // Switch context to Project B before message resolves
    mocks.projectContext = {
      locale: "en",
      scope: "project",
      projectId: "proj-b",
      projectName: "Project B",
      screenType: "overview",
      screenParam: null,
      screenTitle: "Project Overview",
    };
    rerender();

    const convB: CopilotConversation = {
      id: "conv-b",
      project_id: "proj-b",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
    };
    mocks.createCopilotConversation.mockResolvedValue(convB);
    await act(async () => {
      await result.current.ensureConversation();
    });
    expect(result.current.activeConversationId).toBe("conv-b");

    // Now resolve the old message from Project A
    await act(async () => {
      resolveMessagePromise({
        id: "msg-a",
        role: "assistant",
        content: "Response for Project A",
        sources: [],
        actions: [],
        suggested_prompts: [],
        input_tokens: 10,
        output_tokens: 20,
        total_tokens: 30,
        created_at: new Date().toISOString(),
      });
      await sendPromise;
    });

    // Active conversation (conv-b) must NOT have the message from conv-a
    expect(result.current.activeConversation?.id).toBe("conv-b");
    expect(result.current.activeConversation?.messages).toHaveLength(0);
  });

  it("blocks selecting a conversation belonging to another project or global scope while in project context", async () => {
    const foreignConv: CopilotConversationDetail = {
      id: "conv-other",
      project_id: "proj-other",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
      messages: [],
    };
    mocks.getCopilotConversation.mockResolvedValue(foreignConv);

    const { result } = renderHook(() => useCopilotConversation());

    await act(async () => {
      await result.current.selectConversation("conv-other");
    });

    expect(result.current.error).toBe("error_scope_project_mismatch");
    expect(result.current.activeConversationId).toBeNull();

    // Also verify global conversation is blocked in project context
    const globalConv: CopilotConversationDetail = {
      id: "conv-global",
      project_id: null,
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
      messages: [],
    };
    mocks.getCopilotConversation.mockResolvedValue(globalConv);

    await act(async () => {
      await result.current.selectConversation("conv-global");
    });

    expect(result.current.error).toBe("error_scope_project_mismatch");
    expect(result.current.activeConversationId).toBeNull();
  });

  it("enforces 4,000 character maximum limit", async () => {
    const { result } = renderHook(() => useCopilotConversation());

    const tooLongText = "a".repeat(4001);
    await act(async () => {
      await result.current.sendMessage(tooLongText);
    });

    expect(result.current.error).toBe("error_message_too_long");
    expect(mocks.sendCopilotMessage).not.toHaveBeenCalled();
  });

  it("retains the first user message after creating its conversation", async () => {
    const createdConv: CopilotConversation = {
      id: "conv-first-message",
      project_id: "proj-a",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
    };
    mocks.createCopilotConversation.mockResolvedValue(createdConv);
    mocks.sendCopilotMessage.mockResolvedValue({
      id: "assistant-first-message",
      role: "assistant",
      content: "Hello",
      sources: [],
      actions: [],
      suggested_prompts: [],
      input_tokens: 1,
      output_tokens: 1,
      total_tokens: 2,
      created_at: new Date().toISOString(),
    } satisfies CopilotMessage);

    const { result } = renderHook(() => useCopilotConversation());

    await act(async () => {
      await result.current.sendMessage("My first question");
    });

    expect(result.current.activeConversation?.id).toBe("conv-first-message");
    expect(result.current.activeConversation?.messages.map((message) => message.role)).toEqual([
      "user",
      "assistant",
    ]);
    expect(result.current.activeConversation?.messages[0]?.content).toBe("My first question");
  });

  it("transitions action to confirmed then succeeded, and triggers resource invalidation", async () => {
    const convWithAction: CopilotConversationDetail = {
      id: "conv-action",
      project_id: "proj-a",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
      messages: [
        {
          id: "msg-1",
          role: "assistant",
          content: "Action offered",
          sources: [],
          actions: [],
          suggested_prompts: [],
          pending_action: {
            id: "action-1",
            action_type: "start_analysis",
            description: "Run analysis",
            expires_at: new Date(Date.now() + 60000).toISOString(),
            confirmation_token: "token-1",
            status: "offered",
          },
          input_tokens: 0,
          output_tokens: 0,
          total_tokens: 0,
          created_at: new Date().toISOString(),
        },
      ],
    };

    mocks.createCopilotConversation.mockResolvedValue(convWithAction);
    mocks.getCopilotConversation.mockResolvedValue(convWithAction);

    const actionResult: CopilotActionResult = {
      action_id: "action-1",
      status: "succeeded",
      result: { pipeline_run_id: "run-1" },
    };
    mocks.confirmCopilotAction.mockResolvedValue(actionResult);

    const { result } = renderHook(() => useCopilotConversation());

    await act(async () => {
      await result.current.selectConversation("conv-action");
    });

    await act(async () => {
      const res = await result.current.confirmAction("action-1", "token-1");
      expect(res?.status).toBe("succeeded");
    });

    // Check action status updated in state
    const action = result.current.activeConversation?.messages[0].pending_action;
    expect(action?.status).toBe("succeeded");

    // Check invalidation was triggered for project data
    expect(mocks.invalidateResources).toHaveBeenCalledWith({ prefix: "project-" });
  });

  it("re-initializes conversation if sendMessage is called when activeConversation.project_id mismatches current route", async () => {
    // Start with conversation for proj-a
    const convA: CopilotConversationDetail = {
      id: "conv-a",
      project_id: "proj-a",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
      messages: [],
    };
    mocks.getCopilotConversation.mockResolvedValue(convA);
    mocks.sendCopilotMessage.mockResolvedValue({
      id: "msg-b",
      role: "assistant",
      content: "Answer for Project B",
      sources: [],
      actions: [],
      suggested_prompts: [],
      input_tokens: 0,
      output_tokens: 0,
      total_tokens: 0,
      created_at: new Date().toISOString(),
    });

    const { result, rerender } = renderHook(() => useCopilotConversation());

    await act(async () => {
      await result.current.selectConversation("conv-a");
    });
    expect(result.current.activeConversationId).toBe("conv-a");

    // Route transitions to proj-b
    mocks.projectContext = {
      locale: "en",
      scope: "project",
      projectId: "proj-b",
      projectName: "Project B",
      screenType: "overview",
      screenParam: null,
      screenTitle: "Project Overview",
    };
    rerender();

    const convB: CopilotConversation = {
      id: "conv-b",
      project_id: "proj-b",
      locale: "en",
      summary: null,
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
    };
    mocks.createCopilotConversation.mockResolvedValue(convB);

    await act(async () => {
      await result.current.sendMessage("Hello in Project B");
    });

    // Verify it ensured a new conversation for proj-b instead of sending to conv-a
    expect(mocks.createCopilotConversation).toHaveBeenCalledWith("proj-b", "en");
    expect(mocks.sendCopilotMessage).toHaveBeenCalledWith("conv-b", "Hello in Project B", {
      screen_type: "overview",
      screen_title: "Project Overview",
      screen_param: null,
      project_name: "Project B",
    });
  });

  it("updates conversation title via updateConversationTitle", async () => {
    const conv: CopilotConversation = {
      id: "conv-rename",
      project_id: "proj-a",
      locale: "en",
      summary: "Old Title",
      last_message_at: null,
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
    };
    mocks.createCopilotConversation.mockResolvedValue(conv);
    mocks.updateCopilotConversation.mockResolvedValue({ ...conv, summary: "New Custom Title" });

    const { result } = renderHook(() => useCopilotConversation());

    await act(async () => {
      await result.current.ensureConversation();
    });
    expect(result.current.activeConversation?.summary).toBe("Old Title");

    await act(async () => {
      await result.current.updateConversationTitle("conv-rename", "New Custom Title");
    });

    expect(mocks.updateCopilotConversation).toHaveBeenCalledWith("conv-rename", "New Custom Title");
    expect(result.current.activeConversation?.summary).toBe("New Custom Title");
  });
});
