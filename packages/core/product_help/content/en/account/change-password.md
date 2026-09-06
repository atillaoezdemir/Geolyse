---
id: change-password
version: 1
title: Changing Your Administrator Password
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - how to change administrator password
  - update account password safely
  - password complexity requirements in geolyse
  - reset or change login credentials
keywords:
  - change password
  - update password
  - credentials
  - security
  - password policy
  - account
suggested_prompts:
  - "How do I change my administrator password?"
  - "What are the password security requirements?"
actions:
  - open_account
related_articles:
  - account-security
  - signing-in
  - account-profile
last_reviewed: 2026-09-05
---

## Short answer

Administrators can securely update their access credentials within Account settings by validating their current password and providing a new compliant secret.

## Steps

1. Navigate to Account from the main navigation sidebar and select the Security tab.
2. Locate the Change Password form and enter your existing credentials into the Current Password field.
3. Type your proposed new password into the New Password field, meeting all complexity criteria.
4. Re-type the exact new password into the Confirm New Password verification field.
5. Click Update password to submit and cryptographically hash the updated secret in the database.

## What happens next?

The security layer hashes your new secret with modern cryptographic standards, invalidating previous session tokens and requiring re-authentication.

## Important notes

- Passwords must be at least 8 characters long and should contain a mix of uppercase letters, lowercase letters, numbers, and symbols.
- Copilot is strictly prevented from inspecting, modifying, or resetting administrator passwords under all circumstances.
- If the existing password is completely lost, a manual reset must be executed through server environment settings or database administration.
