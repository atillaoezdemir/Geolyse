---
id: session-timeout
version: 1
title: Handling Expired Sessions and Re-Authentication
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - session expired
  - http 401 unauthorized
  - logged out automatically
  - re-authenticate session
keywords:
  - session
  - token
  - jwt
  - expired
  - timeout
  - unauthorized
suggested_prompts:
  - "Why was I suddenly redirected to the login screen?"
  - "How do I restore my session after a timeout?"
actions:
  - open_account
related_articles:
  - login-problem
  - permission-problem
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
User sessions expire automatically after a prolonged period of inactivity or when authentication tokens reach their configured maximum lifetime, returning HTTP 401 Unauthorized errors on API calls.

## Steps
1. If you encounter a Session Expired banner or are redirected to the sign-in page, review your current work.
2. Enter your administrator credentials on the login screen.
3. Click Sign In to establish a fresh authentication session.
4. Once authenticated, the application automatically returns you to the screen you were previously viewing.
5. If the session continues expiring unusually fast, verify your device's system clock synchronization.

## What happens next?
The backend issues a new cryptographically signed JWT token, restoring full administrative privileges and resuming live WebSocket connections for Copilot and pipeline monitors.

## Important notes
Automated session expiration is an essential security measure safeguarding administrative audit tools against unattended browser hijacking. In-progress pipeline runs and background tasks on the server continue running uninterrupted even when your client session expires.
