import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { CopilotPendingAction } from "@/api/types";
import { CopilotPendingActionCard } from "./copilot-pending-action-card";

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string, values?: Record<string, string>) => {
    if (values && values.time) return `${key}:${values.time}`;
    return key;
  },
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), refresh: vi.fn() }),
}));

vi.mock("@/hooks/use-copilot", () => ({
  useCopilot: () => ({
    confirmAction: vi.fn(),
    cancelAction: vi.fn(),
  }),
}));

describe("CopilotPendingActionCard", () => {
  afterEach(() => {
    cleanup();
  });

  const baseAction: CopilotPendingAction = {
    id: "action-123",
    action_type: "start_analysis",
    description: "Start automated analysis run for this project.",
    expires_at: new Date(Date.now() + 60000).toISOString(),
    confirmation_token: "test-token-123",
    status: "offered",
  };

  it("renders offered state with confirm and cancel buttons", () => {
    render(<CopilotPendingActionCard pendingAction={{ ...baseAction, status: "offered" }} />);

    expect(screen.getByText("Start automated analysis run for this project.")).toBeDefined();
    expect(screen.getByRole("button", { name: "pending_action_confirm" })).toBeDefined();
    expect(screen.getByRole("button", { name: "pending_action_cancel" })).toBeDefined();
  });

  it("renders confirmed state with processing indicator", () => {
    render(<CopilotPendingActionCard pendingAction={{ ...baseAction, status: "confirmed" }} />);

    expect(screen.getByText("pending_action_processing")).toBeDefined();
    expect(screen.queryByRole("button", { name: "pending_action_confirm" })).toBeNull();
  });

  it("renders succeeded state with success checkmark text", () => {
    render(<CopilotPendingActionCard pendingAction={{ ...baseAction, status: "succeeded" }} />);

    expect(screen.getByText("pending_action_success")).toBeDefined();
    expect(screen.queryByRole("button", { name: "pending_action_confirm" })).toBeNull();
  });

  it("renders failed state with failure text", () => {
    render(<CopilotPendingActionCard pendingAction={{ ...baseAction, status: "failed" }} />);

    expect(screen.getByText("pending_action_failed")).toBeDefined();
    expect(screen.queryByRole("button", { name: "pending_action_confirm" })).toBeNull();
  });

  it("renders cancelled state with cancelled text", () => {
    render(<CopilotPendingActionCard pendingAction={{ ...baseAction, status: "cancelled" }} />);

    expect(screen.getByText("pending_action_cancelled")).toBeDefined();
    expect(screen.queryByRole("button", { name: "pending_action_confirm" })).toBeNull();
  });

  it("renders expired state when status is expired", () => {
    render(<CopilotPendingActionCard pendingAction={{ ...baseAction, status: "expired" }} />);

    expect(screen.getByText("pending_action_expired")).toBeDefined();
    expect(screen.queryByRole("button", { name: "pending_action_confirm" })).toBeNull();
  });
});
