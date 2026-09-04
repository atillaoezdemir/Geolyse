"use client";

import { useCallback } from "react";

import { getCurrentProfile } from "@/api/auth";
import { useResource } from "@/hooks/use-resource";

export function useProfile() {
  const loader = useCallback(() => getCurrentProfile(), []);
  return useResource(loader, true, "admin-profile");
}
