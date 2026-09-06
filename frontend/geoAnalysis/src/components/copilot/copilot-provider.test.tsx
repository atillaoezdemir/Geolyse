import { render, screen, act } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { CopilotProvider } from "./copilot-provider";
import { useCopilot } from "@/hooks/use-copilot";

const mockSendMessage = vi.fn();

vi.mock("@/hooks/use-copilot-conversation", () => ({
  useCopilotConversation: () => ({
    scope: "project",
    projectId: "p1",
    projectName: "Project 1",
    activeConversationId: "c1",
    activeConversation: null,
    conversations: [],
    isLoading: false,
    isSending: false,
    error: null,
    sendMessage: mockSendMessage,
    confirmAction: vi.fn(),
    cancelAction: vi.fn(),
    selectConversation: vi.fn(),
    removeConversation: vi.fn(),
    updateConversationTitle: vi.fn(),
    startNewConversation: vi.fn(),
    ensureConversation: vi.fn(),
  }),
}));

vi.mock("@/hooks/use-copilot-project-context", () => ({
  useCopilotProjectContext: () => ({
    locale: "en",
    scope: "project",
    projectId: "p1",
    projectName: "Project 1",
    screenType: "recommendations",
    screenParam: null,
    screenTitle: "Recommendations",
  }),
}));

vi.mock("./copilot-drawer", () => ({
  CopilotDrawer: () => <div data-testid="copilot-drawer" />,
}));

function Consumer() {
  const {
    isOpen,
    screenType,
    screenParam,
    screenTitle,
    composerText,
    setComposerText,
    askQuestion,
  } = useCopilot();

  return (
    <div>
      <span data-testid="screenType">{screenType}</span>
      <span data-testid="screenTitle">{screenTitle}</span>
      <span data-testid="screenParam">{String(screenParam)}</span>
      <span data-testid="isOpen">{String(isOpen)}</span>
      <span data-testid="composerText">{composerText}</span>
      <button onClick={() => askQuestion("Auto question?", true)}>Auto Ask</button>
      <button onClick={() => askQuestion("Draft question?", false)}>Draft Ask</button>
      <button onClick={() => setComposerText("Direct text")}>Set Text</button>
    </div>
  );
}

describe("CopilotProvider", () => {
  it("provides screen context and askQuestion helper", async () => {
    render(
      <CopilotProvider>
        <Consumer />
      </CopilotProvider>
    );

    expect(screen.getByTestId("screenType").textContent).toBe("recommendations");
    expect(screen.getByTestId("screenTitle").textContent).toBe("Recommendations");
    expect(screen.getByTestId("screenParam").textContent).toBe("null");
    expect(screen.getByTestId("isOpen").textContent).toBe("false");

    // Test askQuestion with autoSend = true
    await act(async () => {
      screen.getByText("Auto Ask").click();
    });

    expect(screen.getByTestId("isOpen").textContent).toBe("true");
    expect(mockSendMessage).toHaveBeenCalledWith("Auto question?");

    // Test askQuestion with autoSend = false
    await act(async () => {
      screen.getByText("Draft Ask").click();
    });

    expect(screen.getByTestId("composerText").textContent).toBe("Draft question?");

    // Test setComposerText
    await act(async () => {
      screen.getByText("Set Text").click();
    });

    expect(screen.getByTestId("composerText").textContent).toBe("Direct text");
  });
});
