import { apiJson } from "@/api/client";
import type { AdminProfile, AdminProfileUpdate, PasswordChange } from "@/api/types";

export function getCurrentProfile(): Promise<AdminProfile> {
  return apiJson<AdminProfile>("/auth/me");
}

export function updateCurrentProfile(values: AdminProfileUpdate): Promise<AdminProfile> {
  return apiJson<AdminProfile>("/auth/me", {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(values),
  });
}

export function changeCurrentPassword(values: PasswordChange): Promise<void> {
  return apiJson<void>("/auth/me/password", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(values),
  });
}
