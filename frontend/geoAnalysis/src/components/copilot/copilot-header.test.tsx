import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CopilotHeader } from "./copilot-header";
import type { CopilotConversationDetail, CopilotMessage } from "@/api/types";

const mocks = vi.hoisted(() => ({
  scope: "project" as const,
  projectName: "Test Project",
  projectId: "proj-1",
  activeConversation: null as CopilotConversationDetail | null,
  isHistoryOpen: false,
  toggleHistory: vi.fn(),
  closeDrawer: vi.fn(),
  startNewConversation: vi.fn(),
  isLoading: false,
}));

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string) => key,
}));

vi.mock("@/hooks/use-copilot", () => ({
  useCopilot: () => ({
    scope: mocks.scope,
    projectName: mocks.projectName,
    projectId: mocks.projectId,
    activeConversation: mocks.activeConversation,
    isHistoryOpen: mocks.isHistoryOpen,
    toggleHistory: mocks.toggleHistory,
    closeDrawer: mocks.closeDrawer,
    startNewConversation: mocks.startNewConversation,
    isLoading: mocks.isLoading,
  }),
}));

describe("CopilotHeader", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mocks.activeConversation = null;
  });

  afterEach(() => {
    cleanup();
  });

  it("renders export chat button as disabled when there are no messages", () => {
    mocks.activeConversation = null;
    render(<CopilotHeader />);

    const exportBtn = screen.getByTitle("export_chat") as HTMLButtonElement;
    expect(exportBtn).toBeDefined();
    expect(exportBtn.disabled).toBe(true);
  });

  it("renders export chat button as enabled when activeConversation has messages", () => {
    mocks.activeConversation = {
      id: "conv-123",
      project_id: "proj-1",
      locale: "en",
      summary: "Sample Chat",
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
      messages: [
        {
          id: "m1",
          role: "user",
          content: "Hello",
          sources: [],
          actions: [],
          suggested_prompts: [],
          input_tokens: 10,
          output_tokens: 0,
          total_tokens: 10,
          created_at: new Date().toISOString(),
        } as CopilotMessage,
      ],
    };

    render(<CopilotHeader />);

    const exportBtn = screen.getByTitle("export_chat") as HTMLButtonElement;
    expect(exportBtn.disabled).toBe(false);
  });

  it("creates blob and triggers markdown file download when clicked", () => {
    const createObjectURLMock = vi.fn(() => "blob:http://localhost/test-uuid");
    const revokeObjectURLMock = vi.fn();
    window.URL.createObjectURL = createObjectURLMock;
    window.URL.revokeObjectURL = revokeObjectURLMock;

    const holder: { clickedAnchor: HTMLAnchorElement | null } = { clickedAnchor: null };
    const originalAppendChild = document.body.appendChild.bind(document.body);
    const originalRemoveChild = document.body.removeChild.bind(document.body);

    const appendChildSpy = vi.spyOn(document.body, "appendChild").mockImplementation((node) => {
      if (node instanceof HTMLAnchorElement) {
        holder.clickedAnchor = node;
        vi.spyOn(node, "click").mockImplementation(() => {});
      }
      return originalAppendChild(node);
    });

    const removeChildSpy = vi.spyOn(document.body, "removeChild").mockImplementation((node) => {
      return originalRemoveChild(node);
    });

    mocks.activeConversation = {
      id: "conv-456",
      project_id: "proj-1",
      locale: "en",
      summary: "Audit Discussion",
      expires_at: new Date().toISOString(),
      created_at: new Date().toISOString(),
      messages: [
        {
          id: "m1",
          role: "user",
          content: "What is my score?",
          sources: [],
          actions: [],
          suggested_prompts: [],
          input_tokens: 5,
          output_tokens: 0,
          total_tokens: 5,
          created_at: new Date().toISOString(),
        } as CopilotMessage,
        {
          id: "m2",
          role: "assistant",
          content: "Your score is 78/100.",
          sources: [],
          actions: [],
          suggested_prompts: [],
          input_tokens: 5,
          output_tokens: 10,
          total_tokens: 15,
          created_at: new Date().toISOString(),
        } as CopilotMessage,
      ],
    };

    render(<CopilotHeader />);

    const exportBtn = screen.getByTitle("export_chat") as HTMLButtonElement;
    fireEvent.click(exportBtn);

    expect(createObjectURLMock).toHaveBeenCalledTimes(1);
    expect(holder.clickedAnchor).not.toBeNull();
    expect(holder.clickedAnchor?.download).toBe("geobot-chat-conv-456.md");
    expect(holder.clickedAnchor?.href).toBe("blob:http://localhost/test-uuid");
    expect(revokeObjectURLMock).toHaveBeenCalledWith("blob:http://localhost/test-uuid");

    appendChildSpy.mockRestore();
    removeChildSpy.mockRestore();
  });
});
