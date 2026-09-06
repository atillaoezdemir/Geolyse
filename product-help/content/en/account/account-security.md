---
id: account-security
version: 1
title: Administrator Account Security and Session Isolation
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - how geolyse protects administrator credentials
  - best practices for account security
  - session isolation and secure cookie handling
  - preventing unauthorized platform access
keywords:
  - security
  - session isolation
  - http-only cookies
  - credential safety
  - hardening
  - protection
suggested_prompts:
  - "How does GEOlyse ensure administrator account security?"
  - "What session management safeguards are in place?"
actions:
  - open_account
related_articles:
  - change-password
  - logout-and-session-revocation
  - admin-access
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse enforces comprehensive administrative account security through cryptographic password hashing, strict session isolation, and hardened browser storage policies.

## Steps

1. Examine cookie attributes: Authentication tokens are stored exclusively in HttpOnly, SameSite=Lax, and Secure cookies to block client-side script inspection.
2. Verify network transport: Confirm that all access to the web dashboard and REST API occurs over encrypted TLS (HTTPS) connections.
3. Maintain credential hygiene: Rotate administrator passwords regularly and ensure they are not reused across external services.
4. Terminate sessions on shared hardware: Use the explicit Sign out option whenever leaving non-dedicated or shared administrative computers.
5. Protect server configurations: Keep backend environment variable files containing database connection secrets and AI provider keys strictly locked down.

## What happens next?

Automated security middleware monitors inbound requests, enforces token signatures, and terminates dormant sessions when inactivity limits are reached.

## Important notes

- Copilot is sandboxed and completely barred from inspecting environment secrets, session cookies, or administrator account tables.
- The dedicated single-admin model inherently eliminates privilege escalation vulnerabilities, multi-tenant leaks, and unauthorized user invitations.
- Authentication events and security transitions are written to system logs to maintain institutional compliance and accountability.
