---
id: login-problem
version: 1
title: Troubleshooting Administrator Login and Credential Issues
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - cannot login
  - login failed
  - invalid credentials error
  - recover admin password
keywords:
  - login
  - credentials
  - password
  - admin user
  - auth
  - reset password
suggested_prompts:
  - "Why am I getting an Invalid Credentials error on login?"
  - "How can I reset the administrator password in GEOlyse?"
actions:
  - open_account
related_articles:
  - session-expired
  - permission-problem
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Login failures occur when an incorrect administrator email or password is submitted, when Caps Lock is enabled, or when backend authentication services cannot reach the platform database.

## Steps
1. On the login screen, carefully re-enter the primary administrator email and password.
2. Check your keyboard to verify that Caps Lock is disabled.
3. Ensure that your browser is not automatically filling outdated credentials from a password autofill extension.
4. If you have forgotten the password, access the server terminal and run the administrative CLI reset script (python create_admin.py) to establish a new password.
5. Return to the login portal, enter the new credentials, and sign in.

## What happens next?
Upon valid credential validation, the authentication service issues an HTTP-only JWT session cookie and redirects you directly to your authenticated platform dashboard.

## Important notes
GEOlyse uses a single-admin authentication model with no public self-service password reset emails. Password resets must be performed through secure command-line tools on the host server to ensure airtight institutional security.
