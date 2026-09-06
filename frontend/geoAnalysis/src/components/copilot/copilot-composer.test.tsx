import { cleanup, render, screen, fireEvent, act } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CopilotComposer } from "./copilot-composer";

const mocks = vi.hoisted(() => ({
  sendMessage: vi.fn(),
  setComposerText: vi.fn(),
  isSending: false,
  composerText: "",
}));

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string, values?: Record<string, unknown>) => {
    if (key === "composer_char_limit" && values) return `${values.count} / 4000`;
    return key;
  },
}));

vi.mock("@/hooks/use-copilot", () => ({
  useCopilot: () => ({
    sendMessage: mocks.sendMessage,
    setComposerText: mocks.setComposerText,
    isSending: mocks.isSending,
    composerText: mocks.composerText,
  }),
}));

describe("CopilotComposer", () => {
  afterEach(() => {
    cleanup();
    vi.clearAllMocks();
    delete (window as unknown as { SpeechRecognition?: unknown }).SpeechRecognition;
    delete (window as unknown as { webkitSpeechRecognition?: unknown }).webkitSpeechRecognition;
  });

  beforeEach(() => {
    mocks.sendMessage.mockReset();
    mocks.setComposerText.mockReset();
    mocks.isSending = false;
    mocks.composerText = "";
  });

  it("renders textarea, send button, and mic button", () => {
    render(<CopilotComposer />);
    expect(screen.getByPlaceholderText("composer_placeholder")).toBeDefined();
    expect(screen.getByTitle("send")).toBeDefined();
    expect(screen.getByTitle("voice_not_supported")).toBeDefined();
  });

  it("syncs external composerText into local content and resets composerText", () => {
    mocks.composerText = "Hello from external prompt";
    render(<CopilotComposer />);

    const textarea = screen.getByPlaceholderText("composer_placeholder") as HTMLTextAreaElement;
    expect(textarea.value).toBe("Hello from external prompt");
    expect(mocks.setComposerText).toHaveBeenCalledWith("");
  });

  it("sends message on Enter key without shift", async () => {
    render(<CopilotComposer />);
    const textarea = screen.getByPlaceholderText("composer_placeholder") as HTMLTextAreaElement;

    await userEvent.type(textarea, "Test message");
    fireEvent.keyDown(textarea, { key: "Enter", shiftKey: false });

    expect(mocks.sendMessage).toHaveBeenCalledWith("Test message");
    expect(textarea.value).toBe("");
  });

  it("sends message when clicking Send button", async () => {
    render(<CopilotComposer />);
    const textarea = screen.getByPlaceholderText("composer_placeholder") as HTMLTextAreaElement;

    await userEvent.type(textarea, "Click send test");
    const sendButton = screen.getByTitle("send");
    await userEvent.click(sendButton);

    expect(mocks.sendMessage).toHaveBeenCalledWith("Click send test");
    expect(textarea.value).toBe("");
  });

  it("handles SpeechRecognition start, result, and end lifecycle", async () => {
    type RecognitionInstance = {
      continuous: boolean;
      interimResults: boolean;
      lang: string;
      start: ReturnType<typeof vi.fn>;
      stop: ReturnType<typeof vi.fn>;
      abort: ReturnType<typeof vi.fn>;
      onstart: (() => void) | null;
      onresult: ((event: unknown) => void) | null;
      onerror: ((event: unknown) => void) | null;
      onend: (() => void) | null;
    };

    let createdRecognition: RecognitionInstance | null = null;

    class MockSpeechRecognition {
      continuous = false;
      interimResults = false;
      lang = "";
      start = vi.fn(() => {
        if (this.onstart) this.onstart();
      });
      stop = vi.fn(() => {
        if (this.onend) this.onend();
      });
      abort = vi.fn();
      onstart: (() => void) | null = null;
      onresult: ((event: unknown) => void) | null = null;
      onerror: ((event: unknown) => void) | null = null;
      onend: (() => void) | null = null;

      constructor() {
        createdRecognition = [this][0];
      }
    }

    (window as unknown as { SpeechRecognition: typeof MockSpeechRecognition }).SpeechRecognition =
      MockSpeechRecognition;

    render(<CopilotComposer />);

    // Mic button should now be enabled and have voice_input title
    const micButton = screen.getByTitle("voice_input");
    expect(micButton).toBeDefined();

    // Click to start listening
    await userEvent.click(micButton);

    expect(createdRecognition).not.toBeNull();
    expect((createdRecognition as unknown as RecognitionInstance).start).toHaveBeenCalled();
    expect((createdRecognition as unknown as RecognitionInstance).lang).toBe("en-US");

    // Button should now show listening state
    expect(screen.getByTitle("Listening... Click to stop")).toBeDefined();

    // Emit result
    act(() => {
      if (createdRecognition?.onresult) {
        createdRecognition.onresult({
          results: [[{ transcript: "voice transcribed text" }]],
        });
      }
    });

    const textarea = screen.getByPlaceholderText("composer_placeholder") as HTMLTextAreaElement;
    expect(textarea.value).toBe("voice transcribed text");

    // Click to stop
    await userEvent.click(screen.getByTitle("Listening... Click to stop"));
    expect((createdRecognition as unknown as RecognitionInstance).stop).toHaveBeenCalled();
  });
});
