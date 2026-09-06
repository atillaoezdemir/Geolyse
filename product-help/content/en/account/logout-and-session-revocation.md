---
id: logout-and-session-revocation
version: 1
title: Logging Out and Revoking Sessions
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - how to log out of geolyse safely
  - revoking active authentication session
  - clearing auth cookies and cached tokens
  - terminating administrator access
keywords:
  - logout
  - sign out
  - session revocation
  - clear cookies
  - terminate session
  - security
suggested_prompts:
  - "How do I safely sign out of GEOlyse?"
  - "Does logging out invalidate all cached authentication cookies?"
actions:
  - open_account
related_articles:
  - signing-in
  - session-expired
  - account-security
last_reviewed: 2026-09-05
---

## Short answer

Logging out of GEOlyse invalidates your active administrative session on the server and purges all authentication cookies and cached tokens from your browser.

## Steps

1. Click on the administrator profile badge or the Account link in the primary navigation menu.
2. Select the Sign out or Log out button in the account management view.
3. Confirm the action if prompted by your browser or confirmation dialog.
4. Wait while the client sends a session revocation request to the backend authentication service.
5. Verify that you are automatically returned to the public administrative sign-in screen.

## What happens next?

The server marks the session token as revoked and the browser deletes the authentication cookie, blocking subsequent protected API requests until re-authentication.

## Important notes

- Background pipeline runs, crawling jobs, and scheduled reports continue operating on the server without interruption after sign out.
- Always perform an explicit sign out when finishing administrative work on shared, public, or loaner hardware.
- Merely closing the browser window might not immediately revoke session cookies depending on local browser session restore settings.
