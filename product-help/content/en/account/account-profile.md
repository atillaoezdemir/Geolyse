---
id: account-profile
version: 1
title: Managing Administrator Profile and Contact Details
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - view and update administrator profile
  - change admin contact email address
  - manage account profile settings
  - where to find administrator profile info
keywords:
  - profile
  - admin profile
  - contact email
  - username
  - account settings
  - administrator
suggested_prompts:
  - "Where can I view my administrator profile settings?"
  - "How do I update my primary notification email?"
actions:
  - open_account
related_articles:
  - change-password
  - admin-access
  - account-security
last_reviewed: 2026-09-05
---

## Short answer

The Account Profile view provides management tools for reviewing administrator credentials, display information, and primary notification contact details.

## Steps

1. Open the Account section by clicking the user avatar or Account item in the primary navigation sidebar.
2. Locate the Profile Details card displaying your assigned username and registered administrative email.
3. Update your contact email address or system display name within the corresponding input fields.
4. Click Save changes to persist your updated profile configuration to the application database.
5. Review the green confirmation notification indicating that your profile updates have been successfully applied.

## What happens next?

Updated profile information takes effect immediately across platform audit records, administrative email alerts, and generated formal report metadata.

## Important notes

- Under GEOlyse's single-admin model, the profile represents the sole administrative user responsible for the entire system.
- Updating your notification email modifies system communication targets without altering your primary login username or secret.
- Copilot is restricted by system security policies from viewing or altering administrator profile credentials.
