import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import AccountPage from "./page";

const mocks = vi.hoisted(() => ({
  profile: {
    data: {
      id: "12345678-1234-5678-1234-567812345678",
      username: "admin",
      email: "admin@example.com",
      created_at: "2026-08-11T00:00:00Z",
    },
    isLoading: false,
    error: null as string | null,
    reload: vi.fn(),
  },
  updateProfile: vi.fn(),
  changePassword: vi.fn(),
  logout: vi.fn(),
  replace: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  useParams: () => ({ locale: "en" }),
  useRouter: () => ({ replace: mocks.replace }),
}));

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string) => key,
}));

vi.mock("@/hooks/use-profile", () => ({
  useProfile: () => mocks.profile,
}));

vi.mock("@/api/auth", () => ({
  updateCurrentProfile: mocks.updateProfile,
  changeCurrentPassword: mocks.changePassword,
}));

vi.mock("@/lib/auth", () => ({
  logout: mocks.logout,
}));

describe("AccountPage", () => {
  beforeEach(() => {
    mocks.profile.data = {
      id: "12345678-1234-5678-1234-567812345678",
      username: "admin",
      email: "admin@example.com",
      created_at: "2026-08-11T00:00:00Z",
    };
    mocks.profile.isLoading = false;
    mocks.profile.error = null;
    mocks.profile.reload.mockReset();
    mocks.updateProfile.mockReset();
    mocks.changePassword.mockReset();
    mocks.logout.mockReset();
    mocks.replace.mockReset();
  });

  afterEach(cleanup);

  it("loads the profile and keeps save disabled until a value changes", async () => {
    render(<AccountPage />);

    const username = screen.getByLabelText("username_label") as HTMLInputElement;
    const email = screen.getByLabelText("email_label") as HTMLInputElement;
    expect(username.value).toBe("admin");
    expect(email.value).toBe("admin@example.com");
    expect((screen.getByRole("button", { name: "save" }) as HTMLButtonElement).disabled).toBe(true);

    await userEvent.clear(username);
    await userEvent.type(username, "new-admin");
    expect((screen.getByRole("button", { name: "save" }) as HTMLButtonElement).disabled).toBe(false);
  });

  it("shows the existing resource error state and supports retry", async () => {
    mocks.profile.error = "offline";
    render(<AccountPage />);

    expect(screen.getByText("load_error")).toBeDefined();
    await userEvent.click(screen.getByRole("button", { name: "retry" }));
    expect(mocks.profile.reload).toHaveBeenCalledTimes(1);
  });

  it("shows email validation and prevents submission", async () => {
    render(<AccountPage />);
    const email = screen.getByLabelText("email_label");

    await userEvent.clear(email);
    await userEvent.type(email, "not-an-email");
    expect((screen.getByRole("button", { name: "save" }) as HTMLButtonElement).disabled).toBe(true);

    fireEvent.submit(email.closest("form") as HTMLFormElement);
    expect(await screen.findByText("email_error")).toBeDefined();
    expect(mocks.updateProfile).not.toHaveBeenCalled();
  });

  it("sends only changed fields and refreshes the saved values", async () => {
    mocks.updateProfile.mockResolvedValue({
      ...mocks.profile.data,
      email: "next@example.com",
    });
    render(<AccountPage />);
    const email = screen.getByLabelText("email_label");

    await userEvent.clear(email);
    await userEvent.type(email, "NEXT@Example.COM");
    await userEvent.click(screen.getByRole("button", { name: "save" }));

    await waitFor(() => expect(mocks.updateProfile).toHaveBeenCalledWith({ email: "next@example.com" }));
    expect(await screen.findByText("saved_success")).toBeDefined();
    expect((screen.getByRole("button", { name: "save" }) as HTMLButtonElement).disabled).toBe(true);
  });

  it("preserves edits and reports a failed update", async () => {
    mocks.updateProfile.mockRejectedValue(new Error("offline"));
    render(<AccountPage />);
    const username = screen.getByLabelText("username_label") as HTMLInputElement;

    await userEvent.clear(username);
    await userEvent.type(username, "new-admin");
    await userEvent.click(screen.getByRole("button", { name: "save" }));

    expect(await screen.findByText("saved_error")).toBeDefined();
    expect(username.value).toBe("new-admin");
  });

  it("disables save while an update is in progress", async () => {
    let finishUpdate!: (value: typeof mocks.profile.data) => void;
    mocks.updateProfile.mockReturnValue(
      new Promise((resolve) => {
        finishUpdate = resolve;
      }),
    );
    render(<AccountPage />);
    const username = screen.getByLabelText("username_label");
    await userEvent.clear(username);
    await userEvent.type(username, "new-admin");
    const save = screen.getByRole("button", { name: "save" }) as HTMLButtonElement;

    await userEvent.click(save);
    expect(save.disabled).toBe(true);
    await userEvent.click(save);
    expect(mocks.updateProfile).toHaveBeenCalledTimes(1);

    finishUpdate({ ...mocks.profile.data, username: "new-admin" });
    expect(await screen.findByText("saved_success")).toBeDefined();
  });

  it("validates the password form before calling the API", async () => {
    render(<AccountPage />);
    await userEvent.click(screen.getByRole("button", { name: "change_password" }));
    await userEvent.type(screen.getByLabelText("current_password"), "current password");
    await userEvent.type(screen.getByLabelText("new_password"), "too-short");
    await userEvent.type(screen.getByLabelText("confirm_password"), "too-short");
    await userEvent.click(screen.getByRole("button", { name: "update_password" }));

    expect(await screen.findByText("password_length_error")).toBeDefined();
    expect(mocks.changePassword).not.toHaveBeenCalled();
  });

  it("updates password requirements while the user types", async () => {
    render(<AccountPage />);
    await userEvent.click(screen.getByRole("button", { name: "change_password" }));
    const update = screen.getByRole("button", { name: "update_password" }) as HTMLButtonElement;
    expect(update.disabled).toBe(true);

    await userEvent.type(screen.getByLabelText("current_password"), "current password");
    await userEvent.type(screen.getByLabelText("new_password"), "a brand new secure password");
    await userEvent.type(screen.getByLabelText("confirm_password"), "a brand new secure password");

    expect(screen.getAllByText("password_rule_length")).toHaveLength(1);
    expect(screen.getAllByText("password_rule_different")).toHaveLength(1);
    expect(screen.getAllByText("password_rule_match")).toHaveLength(1);
    expect(update.disabled).toBe(false);
  });

  it("signs out and redirects after changing the password", async () => {
    mocks.changePassword.mockResolvedValue(undefined);
    mocks.logout.mockResolvedValue(undefined);
    render(<AccountPage />);
    await userEvent.click(screen.getByRole("button", { name: "change_password" }));
    await userEvent.type(screen.getByLabelText("current_password"), "current password");
    await userEvent.type(screen.getByLabelText("new_password"), "a brand new secure password");
    await userEvent.type(
      screen.getByLabelText("confirm_password"),
      "a brand new secure password",
    );
    await userEvent.click(screen.getByRole("button", { name: "update_password" }));

    await waitFor(() => expect(mocks.changePassword).toHaveBeenCalledTimes(1));
    expect(mocks.logout).toHaveBeenCalledTimes(1);
    expect(mocks.replace).toHaveBeenCalledWith("/en/auth/login?passwordChanged=1");
  });
});
