---
id: project-settings
version: 1
title: Configuring Project Settings
locale: en
visibility: authenticated
contexts:
  - projects
intents:
  - configure project settings
  - edit project parameters
  - change crawl limits and scope
  - manage project configuration
keywords:
  - project settings
  - configuration
  - crawl limits
  - scope rules
  - allowed hosts
  - lifecycle settings
suggested_prompts:
  - "Where can I adjust crawl limits and path rules for a project?"
  - "How do I configure project settings in GEOlyse?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - project-identity
  - crawl-limits
last_reviewed: 2026-09-05
---

## Short answer

Project Settings allows administrators to configure project identity, define URL inclusion and exclusion rules, manage crawl depth and limits, and control project lifecycle actions.

## Steps

1. Select the desired project from the **Projects catalog**.
2. Click the **Settings** tab located in the project navigation bar.
3. Use the sidebar navigation within settings to browse **Identity**, **Crawl Scope**, and **Lifecycle Actions**.
4. Update parameters such as allowed hostnames, path inclusion prefixes, or the maximum URL limit.
5. Review destructive options in the danger zone if you intend to archive or permanently delete the property.
6. Click **Save Changes** at the bottom of the section to commit your updated configuration.

## What happens next?

New configuration settings apply immediately to all subsequent pipeline runs. Historical analysis runs, past scores, and formal reports remain unchanged to preserve audit reproducibility across historical benchmarks.

## Important notes

- Modifying crawl scope settings directly influences which pages are fetched during the next audit run.
- Excluding URLs or reducing crawl limits in settings will never delete existing project data or historical audit logs.
- Only authenticated administrators have permission to modify project settings in GEOlyse's single-admin model.
