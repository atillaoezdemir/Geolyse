import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CopilotEmptyState } from "./copilot-empty-state";
import type { ScreenContextType } from "@/hooks/use-copilot-project-context";

const mocks = vi.hoisted(() => ({
  scope: "project" as const,
  projectName: "Test Project",
  sendMessage: vi.fn(),
  isSending: false,
  screenType: "general" as ScreenContextType,
  screenTitle: "General",
}));

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string) => key,
}));

vi.mock("@/hooks/use-copilot", () => ({
  useCopilot: () => ({
    scope: mocks.scope,
    projectName: mocks.projectName,
    sendMessage: mocks.sendMessage,
    isSending: mocks.isSending,
    screenType: mocks.screenType,
    screenTitle: mocks.screenTitle,
  }),
}));

describe("CopilotEmptyState", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mocks.scope = "project";
    mocks.projectName = "Test Project";
    mocks.screenType = "general";
    mocks.screenTitle = "General";
  });

  afterEach(() => {
    cleanup();
  });

  it("renders keywords tailored prompts when screenType is keywords", () => {
    mocks.screenType = "keywords";
    mocks.screenTitle = "Keywords & AI Visibility";

    render(<CopilotEmptyState />);

    expect(screen.getByText("Keywords & AI Visibility")).toBeDefined();
    expect(screen.getByText("What are the main keyword content gaps?")).toBeDefined();
    expect(screen.getByText("Which terms have highest AI engine visibility?")).toBeDefined();
    expect(screen.getByText("How to optimize for Perplexity & ChatGPT?")).toBeDefined();
  });

  it("renders research_page tailored prompts when screenType is research_page", () => {
    mocks.screenType = "research_page";
    mocks.screenTitle = "Page Audit";

    render(<CopilotEmptyState />);

    expect(screen.getByText("Page Audit")).toBeDefined();
    expect(screen.getByText("Summarize this page's audit signals")).toBeDefined();
    expect(screen.getByText("Why is this page's score at its current level?")).toBeDefined();
    expect(screen.getByText("How can I improve evidence & citations here?")).toBeDefined();
  });

  it("renders recommendations tailored prompts when screenType is recommendations", () => {
    mocks.screenType = "recommendations";
    mocks.screenTitle = "Recommendations";

    render(<CopilotEmptyState />);

    expect(screen.getByText("Recommendations")).toBeDefined();
    expect(screen.getByText("Which recommendations have the highest impact?")).toBeDefined();
    expect(screen.getByText("Show quick wins for this project")).toBeDefined();
    expect(screen.getByText("Explain how tasks affect our GEO score")).toBeDefined();
  });

  it("renders benchmarks tailored prompts when screenType is benchmarks", () => {
    mocks.screenType = "benchmarks";
    mocks.screenTitle = "Benchmarks";

    render(<CopilotEmptyState />);

    expect(screen.getByText("Benchmarks")).toBeDefined();
    expect(screen.getByText("Compare our standing against cluster competitors")).toBeDefined();
    expect(screen.getByText("Where does our university lag behind?")).toBeDefined();
    expect(screen.getByText("Explain the curriculum matrix")).toBeDefined();
  });

  it("renders history tailored prompts when screenType is history", () => {
    mocks.screenType = "history";
    mocks.screenTitle = "Analysis History";

    render(<CopilotEmptyState />);

    expect(screen.getByText("Analysis History")).toBeDefined();
    expect(screen.getByText("Explain the score trend across runs")).toBeDefined();
    expect(screen.getByText("What caused the recent score shift?")).toBeDefined();
    expect(screen.getByText("How often should analysis be rerun?")).toBeDefined();
  });

  it("falls back to default project starter prompts when screenType is general", () => {
    mocks.screenType = "general";
    mocks.screenTitle = "General";

    render(<CopilotEmptyState />);

    expect(screen.getByText("starter_project_1")).toBeDefined();
    expect(screen.getByText("starter_project_2")).toBeDefined();
    expect(screen.getByText("starter_project_3")).toBeDefined();
    expect(screen.getByText("starter_project_4")).toBeDefined();
  });

  it("sends message when clicking a starter prompt button", () => {
    mocks.screenType = "keywords";
    mocks.screenTitle = "Keywords";

    render(<CopilotEmptyState />);

    const promptBtn = screen.getByText("What are the main keyword content gaps?");
    fireEvent.click(promptBtn);

    expect(mocks.sendMessage).toHaveBeenCalledWith("What are the main keyword content gaps?");
  });
});
