import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { CopilotMessage } from "@/api/types";
import { CopilotMessageBubble, MetricScoreBar } from "./copilot-message-bubble";

const mockSetComposerText = vi.fn();
const mockSendMessage = vi.fn();

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string) => key,
}));

vi.mock("@/hooks/use-copilot", () => ({
  useCopilot: () => ({
    setComposerText: mockSetComposerText,
    sendMessage: mockSendMessage,
    screenType: "recommendations",
    scope: "project",
    activeConversation: {
      id: "conv-1",
      messages: [],
    },
  }),
}));

function createMockMessage(partial: Partial<CopilotMessage> & { role: "user" | "assistant"; content: string }): CopilotMessage {
  return {
    id: "msg-1",
    sources: [],
    actions: [],
    suggested_prompts: [],
    input_tokens: 0,
    output_tokens: 0,
    total_tokens: 0,
    created_at: new Date().toISOString(),
    ...partial,
  };
}

describe("MetricScoreBar", () => {
  afterEach(() => {
    cleanup();
  });

  it("renders high score (>= 75) with emerald/green styling", () => {
    render(<MetricScoreBar label="Coverage" score={78} />);

    expect(screen.getByText("Coverage")).toBeDefined();
    const pill = screen.getByText("78/100");
    expect(pill.className).toContain("text-emerald-600");

    const container = pill.closest("div")?.parentElement;
    const fill = container?.querySelector(".bg-emerald-500");
    expect(fill).toBeDefined();
    expect((fill as HTMLElement)?.style.width).toBe("78%");
  });

  it("renders medium score (50-74) with amber styling", () => {
    render(<MetricScoreBar label="Evidence" score={60} />);

    expect(screen.getByText("Evidence")).toBeDefined();
    const pill = screen.getByText("60/100");
    expect(pill.className).toContain("text-amber-600");

    const container = pill.closest("div")?.parentElement;
    const fill = container?.querySelector(".bg-amber-500");
    expect(fill).toBeDefined();
    expect((fill as HTMLElement)?.style.width).toBe("60%");
  });

  it("renders low score (< 50) with red styling", () => {
    render(<MetricScoreBar label="Authority" score={42} />);

    expect(screen.getByText("Authority")).toBeDefined();
    const pill = screen.getByText("42/100");
    expect(pill.className).toContain("text-red-600");

    const container = pill.closest("div")?.parentElement;
    const fill = container?.querySelector(".bg-red-500");
    expect(fill).toBeDefined();
    expect((fill as HTMLElement)?.style.width).toBe("42%");
  });

  it("clamps score between 0 and 100", () => {
    const { unmount } = render(<MetricScoreBar label="Over" score={120} />);
    expect(screen.getByText("100/100")).toBeDefined();
    unmount();

    render(<MetricScoreBar label="Under" score={-10} />);
    expect(screen.getByText("0/100")).toBeDefined();
  });
});

describe("CopilotMessageBubble", () => {
  afterEach(() => {
    cleanup();
    vi.clearAllMocks();
  });

  it("renders user message and calls setComposerText when edit button is clicked", async () => {
    const user = userEvent.setup();
    const message = createMockMessage({
      id: "msg-user-1",
      role: "user",
      content: "Explain how to improve the GEO score",
    });

    render(<CopilotMessageBubble message={message} />);

    expect(screen.getByText("Explain how to improve the GEO score")).toBeDefined();
    const editBtn = screen.getByRole("button", { name: "edit_message" });
    expect(editBtn).toBeDefined();

    await user.click(editBtn);
    expect(mockSetComposerText).toHaveBeenCalledWith("Explain how to improve the GEO score");
  });

  it("renders metric progress bars for citations in markdown content", () => {
    const message = createMockMessage({
      id: "msg-asst-1",
      role: "assistant",
      content: "Here is your analysis breakdown:\n\n- Coverage: 78/100\n- Authority: 45%\n- GEO Score: 85",
    });

    render(<CopilotMessageBubble message={message} isLatestAssistant={false} />);

    expect(screen.getByText("Coverage")).toBeDefined();
    expect(screen.getByText("78/100")).toBeDefined();

    expect(screen.getByText("Authority")).toBeDefined();
    expect(screen.getByText("45/100")).toBeDefined();

    expect(screen.getByText("GEO Score")).toBeDefined();
    expect(screen.getByText("85/100")).toBeDefined();
  });

  it("renders dynamic follow-up chips on the latest assistant response and triggers sendMessage", async () => {
    const user = userEvent.setup();
    const message = createMockMessage({
      id: "msg-asst-latest",
      role: "assistant",
      content: "All audits have completed successfully.",
      suggested_prompts: [],
    });

    render(<CopilotMessageBubble message={message} isLatestAssistant={true} />);

    // In recommendations screenType, expected follow-up chips
    const chip = screen.getByRole("button", { name: /follow_up_prioritize/i });
    expect(chip).toBeDefined();

    await user.click(chip);
    expect(mockSendMessage).toHaveBeenCalledWith("follow_up_prioritize");
  });
});
