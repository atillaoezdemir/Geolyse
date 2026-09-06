---
id: signing-in
version: 1
title: Signing In to GEOlyse
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - how to log into geolyse
  - signing in as administrator
  - troubleshooting login issues
  - entering credentials for geolyse portal
keywords:
  - sign in
  - login
  - credentials
  - password
  - administrator
  - authentication
suggested_prompts:
  - "How do I sign in to the administrator portal?"
  - "What should I do if my login credentials are rejected?"
actions:
  - open_dashboard
  - open_account
related_articles:
  - session-expired
  - account-security
  - change-password
last_reviewed: 2026-09-05
---

## Short answer

Administrators authenticate to GEOlyse using their designated administrative username and secure password on the dedicated portal sign-in interface.

## Steps

1. Navigate to the sign-in screen if you do not have an active authenticated browser session.
2. Enter your registered administrative username or email address into the username input field.
3. Enter your confidential administrator password into the protected password entry field.
4. Click Sign in to dispatch your authentication credentials to the backend verification service.
5. Upon successful credential verification, you will be redirected automatically to the Global Dashboard.

## What happens next?

A cryptographically signed, secure session cookie is set in your browser, granting full administrative privileges to audit projects, pipeline triggers, and platform settings.

## Important notes

- GEOlyse employs a dedicated single-admin architecture with no public user self-registration or multi-tenant team invites.
- Repeated unsuccessful sign-in attempts will trigger automated rate limiting to defend against brute-force attacks.
- If your credentials are not accepted, verify keyboard caps-lock state or contact the system administrator hosting the instance.
