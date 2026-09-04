const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type TokenResponse = {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
};

let accessToken: string | null = null;
let refreshPromise: Promise<string> | null = null;

export class AuthenticationError extends Error {}

export async function login(username: string, password: string): Promise<void> {
  const form = new URLSearchParams({ username, password });
  const response = await fetch(`${apiBaseUrl}/auth/login`, {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form,
  });
  if (!response.ok) {
    throw new AuthenticationError("Invalid username or password.");
  }
  const payload: TokenResponse = await response.json();
  accessToken = payload.access_token;
}

export async function ensureAuthenticated(): Promise<void> {
  if (!accessToken) {
    await refreshAccessToken();
  }
}

export function hasAccessToken(): boolean {
  return accessToken !== null;
}

export async function logout(): Promise<void> {
  try {
    await fetch(`${apiBaseUrl}/auth/logout`, {
      method: "POST",
      credentials: "include",
    });
  } finally {
    accessToken = null;
  }
}

export async function apiFetch(input: string | URL, init: RequestInit = {}): Promise<Response> {
  const token = accessToken ?? (await refreshAccessToken());
  let response = await fetchWithToken(input, init, token);
  if (response.status !== 401) {
    return response;
  }

  accessToken = null;
  const refreshedToken = await refreshAccessToken();
  response = await fetchWithToken(input, init, refreshedToken);
  return response;
}

async function refreshAccessToken(): Promise<string> {
  if (!refreshPromise) {
    refreshPromise = fetch(`${apiBaseUrl}/auth/refresh`, {
      method: "POST",
      credentials: "include",
    })
      .then(async (response) => {
        if (!response.ok) {
          accessToken = null;
          throw new AuthenticationError("Authentication required.");
        }
        const payload: TokenResponse = await response.json();
        accessToken = payload.access_token;
        return payload.access_token;
      })
      .finally(() => {
        refreshPromise = null;
      });
  }
  return refreshPromise;
}

function fetchWithToken(input: string | URL, init: RequestInit, token: string): Promise<Response> {
  const headers = new Headers(init.headers);
  headers.set("Authorization", `Bearer ${token}`);
  return fetch(input, { ...init, headers, credentials: "include" });
}
