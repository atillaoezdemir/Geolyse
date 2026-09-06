---
id: session-expired
version: 1
title: Handling Session Expiration and Reauthentication
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - what to do when session expires
  - session timeout error during use
  - re-authenticate after inactivity
  - automatic token refresh and sign in prompt
keywords:
  - session expired
  - timeout
  - re-authenticate
  - token
  - inactivity
  - security token
suggested_prompts:
  - "Why did my GEOlyse session expire?"
  - "How do I restore my active session without losing unsaved changes?"
actions:
  - open_dashboard
related_articles:
  - signing-in
  - logout-and-session-revocation
  - account-security
last_reviewed: 2026-09-05
---

## Short answer

Administrative sessions automatically expire after a prolonged period of inactivity to prevent unauthorized access and protect sensitive audit data.

## Steps

1. Observe the session expiration warning modal or notification indicating that your active authorization token has lapsed.
2. Enter your current administrative password into the re-authentication prompt displayed on screen.
3. Click Confirm or Sign in to renew your secure session token with the authentication backend.
4. If automatically redirected to the primary sign-in screen, enter your complete administrative credentials.
5. Following successful re-authentication, the application will return you directly to your previous working screen.

## What happens next?

A fresh session token is generated, renewing your administrative authority and resuming real-time dashboard subscriptions and background task monitoring.

## Important notes

- Active background pipeline runs and scheduled crawls continue processing on the server without interruption during session timeouts.
- Inactivity timeouts protect privileged administrator controls if a workstation is temporarily left unattended.
- Verify that browser cookies and local storage are enabled to ensure seamless re-authentication cycles.
