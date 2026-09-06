---
id: project-identity
version: 1
title: Managing Project Identity
locale: en
visibility: authenticated
contexts:
  - projects
intents:
  - manage project identity
  - change project name
  - update project domain
  - rename website in geolyse
keywords:
  - project identity
  - rename project
  - project name
  - canonical root url
  - domain update
  - branding
suggested_prompts:
  - "How do I rename an existing project in GEOlyse?"
  - "Can I update the canonical root URL of a project?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - project-settings
  - url-validation
last_reviewed: 2026-09-05
---

## Short answer

Project Identity settings govern the human-readable display name, descriptive notes, and canonical root domain URL associated with your web property.

## Steps

1. Open your project and select the **Settings** tab.
2. Navigate to the **General Identity** section at the top of the settings page.
3. Edit the **Project Name** field to reflect updated branding, institutional naming, or audit targets.
4. Inspect the **Canonical Root URL** field if the target domain has migrated or changed protocols.
5. Provide optional administrative notes describing the scope or organizational owner of the project.
6. Click **Save Project Identity** to apply and persist your updates.

## What happens next?

The updated project name is immediately reflected across navigation breadcrumbs, benchmark comparison matrices, report headers, and dashboard widgets throughout the platform.

## Important notes

- Renaming a project is completely safe and does not modify past audit scores or historical run records.
- Altering the canonical root URL redefines the crawl boundary for future runs and may cause existing URL trees to be treated as out of scope.
- Root URLs must always adhere to strict validation rules including valid HTTP or HTTPS protocol schemes.
