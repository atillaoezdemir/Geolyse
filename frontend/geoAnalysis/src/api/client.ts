import { apiFetch } from "@/lib/auth";
import { createUuid } from "@/lib/uuid";

export const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly detail: unknown = null,
    public readonly code: string | null = null,
    public readonly retryAfterSeconds: number | null = null,
  ) {
    super(message);
  }
}

export async function apiJson<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await apiFetch(`${apiBaseUrl}${path}`, init);
  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    let detail: unknown = null;
    let code: string | null = null;
    try {
      const payload = (await response.json()) as { detail?: unknown };
      detail = payload.detail ?? null;
      if (typeof detail === "string") {
        message = detail;
      } else if (detail && typeof detail === "object") {
        const structured = detail as { code?: unknown; message?: unknown };
        code = typeof structured.code === "string" ? structured.code : null;
        message = typeof structured.message === "string" ? structured.message : message;
      }
    } catch {
      // The status code remains the authoritative error when no JSON body exists.
    }
    const retryAfter = Number(response.headers.get("Retry-After"));
    throw new ApiError(
      message,
      response.status,
      detail,
      code,
      Number.isFinite(retryAfter) && retryAfter > 0 ? retryAfter : null,
    );
  }
  if (response.status === 204) {
    return undefined as unknown as T;
  }
  return response.json() as Promise<T>;
}

export async function withBrowserIdempotencyKey<T>(
  scope: string,
  operation: (idempotencyKey: string) => Promise<T>,
  explicitKey?: string,
): Promise<T> {
  const storageKey = `geolyse:idempotency:${scope}`;
  const storedKey = typeof window === "undefined" ? null : window.sessionStorage.getItem(storageKey);
  const key = explicitKey ?? storedKey ?? `${scope}:${createUuid()}`;
  if (typeof window !== "undefined") window.sessionStorage.setItem(storageKey, key);
  try {
    const result = await operation(key);
    if (typeof window !== "undefined") window.sessionStorage.removeItem(storageKey);
    return result;
  } catch (error) {
    // A received HTTP response is authoritative; only retain the key for uncertain network errors.
    if (error instanceof ApiError && typeof window !== "undefined") {
      window.sessionStorage.removeItem(storageKey);
    }
    throw error;
  }
}
