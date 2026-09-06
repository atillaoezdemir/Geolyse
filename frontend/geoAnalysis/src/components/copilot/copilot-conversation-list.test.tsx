import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CopilotConversationList } from "./copilot-conversation-list";
import type { CopilotConversation } from "@/api/types";

const mocks = vi.hoisted(() => ({
  conversations: [] as CopilotConversation[],
  activeConversationId: null as string | null,
  scope: "project" as const,
  projectId: "proj-1",
  selectConversation: vi.fn(),
  deleteConversation: vi.fn(),
  updateConversationTitle: vi.fn(),
  toggleHistory: vi.fn(),
}));

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string) => key,
}));

vi.mock("@/hooks/use-copilot", () => ({
  useCopilot: () => ({
    conversations: mocks.conversations,
    activeConversationId: mocks.activeConversationId,
    scope: mocks.scope,
    projectId: mocks.projectId,
    selectConversation: mocks.selectConversation,
    deleteConversation: mocks.deleteConversation,
    updateConversationTitle: mocks.updateConversationTitle,
    toggleHistory: mocks.toggleHistory,
  }),
}));

describe("CopilotConversationList", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mocks.conversations = [
      {
        id: "c1",
        project_id: "proj-1",
        locale: "en",
        summary: "Keyword Gap Analysis",
        created_at: new Date().toISOString(),
        expires_at: new Date().toISOString(),
      },
      {
        id: "c2",
        project_id: "proj-1",
        locale: "en",
        summary: "Citation Optimization",
        created_at: new Date().toISOString(),
        expires_at: new Date().toISOString(),
      },
      {
        id: "c3",
        project_id: "proj-1",
        locale: "en",
        summary: "General Audit",
        created_at: new Date().toISOString(),
        expires_at: new Date().toISOString(),
      },
    ];
  });

  afterEach(() => {
    cleanup();
  });

  it("renders search input and all project conversations initially", () => {
    render(<CopilotConversationList />);

    const searchInput = screen.getByPlaceholderText("history_search_placeholder") as HTMLInputElement;
    expect(searchInput).toBeDefined();
    expect(searchInput.value).toBe("");

    expect(screen.getByText("Keyword Gap Analysis")).toBeDefined();
    expect(screen.getByText("Citation Optimization")).toBeDefined();
    expect(screen.getByText("General Audit")).toBeDefined();
  });

  it("filters conversations based on searchQuery case-insensitively", () => {
    render(<CopilotConversationList />);

    const searchInput = screen.getByPlaceholderText("history_search_placeholder");
    fireEvent.change(searchInput, { target: { value: "keyword" } });

    expect(screen.getByText("Keyword Gap Analysis")).toBeDefined();
    expect(screen.queryByText("Citation Optimization")).toBeNull();
    expect(screen.queryByText("General Audit")).toBeNull();
  });

  it("shows clear button when searchQuery is non-empty and resets search when clicked", () => {
    render(<CopilotConversationList />);

    const searchInput = screen.getByPlaceholderText("history_search_placeholder") as HTMLInputElement;
    fireEvent.change(searchInput, { target: { value: "citation" } });

    expect(screen.queryByText("Keyword Gap Analysis")).toBeNull();
    expect(screen.getByText("Citation Optimization")).toBeDefined();

    const clearButton = screen.getByTitle("Clear search");
    expect(clearButton).toBeDefined();

    fireEvent.click(clearButton);

    expect(searchInput.value).toBe("");
    expect(screen.getByText("Keyword Gap Analysis")).toBeDefined();
    expect(screen.getByText("Citation Optimization")).toBeDefined();
  });

  it("filters out empty conversations that have no messages or summary", () => {
    mocks.conversations = [
      {
        id: "c1",
        project_id: "proj-1",
        locale: "en",
        summary: "Active Discussion",
        last_message_at: new Date().toISOString(),
        created_at: new Date().toISOString(),
        expires_at: new Date().toISOString(),
      },
      {
        id: "c-empty",
        project_id: "proj-1",
        locale: "en",
        summary: null,
        last_message_at: null,
        created_at: new Date().toISOString(),
        expires_at: new Date().toISOString(),
      },
    ];

    render(<CopilotConversationList />);

    expect(screen.getByText("Active Discussion")).toBeDefined();
    expect(screen.queryByText("default_project_chat")).toBeNull();
  });
});
