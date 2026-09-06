---
id: permission-problem
version: 1
title: Resolving Access Denied and Permission Errors
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - access denied error
  - http 403 forbidden admin
  - permission problem
  - cannot open admin screen
keywords:
  - permission
  - access denied
  - http 403
  - forbidden
  - admin role
  - authorization
suggested_prompts:
  - "Why am I getting an Access Denied error on admin screens?"
  - "How do I regain full administrative privileges?"
actions:
  - open_account
  - open_dashboard
related_articles:
  - login-problem
  - session-expired
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
An Access Denied or HTTP 403 Forbidden error appears when an API request targets an administrative endpoint (such as AI Pipeline Admin or Site Fetch Admin) without valid administrator session credentials.

## Steps
1. Note the specific screen where the permission error occurred.
2. Click on Account in the main menu to inspect your active session profile.
3. If the profile indicates an invalid or unauthenticated state, click Sign Out to clear damaged local session tokens.
4. Log back in using the primary administrator account credentials.
5. Re-navigate to the administrative screen (AI Pipeline Admin or Site Fetch).
6. If the error persists, clear your browser cookies for the domain and sign in again.

## What happens next?
A fresh login replaces invalid session tokens with an authoritative administrator JWT, immediately granting access to all protected administrative endpoints and tools.

## Important notes
GEOlyse uses a single-admin architecture without multi-tenant role delegation. There are no partial or read-only team roles. All platform areas are accessible once authenticated under the primary administrator account.
