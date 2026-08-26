<!-- BEGIN:nextjs-agent-rules -->
# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.
<!-- END:nextjs-agent-rules -->

# GEOlyse Frontend Agent Guide

This is the active frontend for GEOlyse. The root `AGENTS.md` still applies for
cross-cutting and backend changes.

## Stack

- Next.js 16 (App Router) and React 19
- TypeScript, Tailwind CSS v4, `next-themes`
- `next-intl` for localization
- `recharts` and `d3` for charts, `framer-motion` for motion
- `lucide-react` and `@carbon/icons-react` for icons

## Commands

```bash
cd frontend/geoAnalysis
npm install
npm run dev
npm run lint
npm run build
```

The app also runs through Docker Compose on host port `3000`.

## Layout

```text
src/
  api/          typed API client and DTO types
  app/[locale]/ App Router pages
  components/   auth-guard, theme-provider, dashboard/, project/, ui/
  hooks/        shared data hooks
  i18n/         next-intl request config
  lib/          auth.ts, get-dictionary.ts, utils.ts
  messages/     de.json, en.json, tr.json
  proxy.ts      next-intl middleware
```

## Routing And Localization

- Every page lives under `src/app/[locale]/`. Locales are `en`, `tr`, `de`, with
  `tr` as the default and `localePrefix: 'always'`.
- Signed-in pages belong in the `(authenticated)` route group, which applies
  `auth-guard.tsx`. Do not add authenticated pages outside that group.
- Add user-facing strings to all three files in `src/messages/`. Do not hardcode
  display text in components.

## API Access

- Call the backend through `src/api/`. `client.ts` exposes `apiJson<T>()` and
  `ApiError`; `types.ts` holds the DTO types mirroring the FastAPI schemas.
- Keep frontend DTO types aligned with `services/api/src/*/schemas.py`. When a
  backend schema changes, update `types.ts` in the same change.
- The base URL comes from `NEXT_PUBLIC_API_URL` (see `.env.example`).
- Do not call `fetch` against the API directly from components; go through the
  `api/` layer so error handling and auth stay consistent.

## Auth

`src/lib/auth.ts` owns the token lifecycle:

- The access token is held **in memory only**. Never write tokens to
  `localStorage`, `sessionStorage`, or a readable cookie.
- The refresh token is an httpOnly cookie; requests that need it use
  `credentials: "include"`.
- `apiFetch` refreshes once on `401` and retries. Concurrent refreshes are
  deduplicated through a shared promise — preserve that behavior.

## Data And State

- Pipeline runs are asynchronous. Trigger endpoints return immediately and the
  UI polls `GET /pipeline-runs/{run_id}` for stage and metric progress.
- Use `src/components/project/resource-state.tsx` for loading, empty, and error
  states instead of writing new one-off variants.
- Do not add mock or placeholder datasets. Render real API data and use the
  resource-state components while it is unavailable.
- `localStorage` is acceptable only for local UI conveniences, never for
  credentials or server-owned data.

## Before Finishing A Change

```bash
npm run lint
npm run build
```

Document any command you could not run and why.
