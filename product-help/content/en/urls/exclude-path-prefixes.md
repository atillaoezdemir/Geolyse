---
id: exclude-path-prefixes
version: 1
title: Excluding Path Prefixes
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - exclude path prefixes
  - skip directory in crawl
  - blacklist url paths
  - ignore news or login sections
keywords:
  - exclude prefix
  - path blacklist
  - skip directory
  - crawler filter
  - ignore paths
  - crawl scope
suggested_prompts:
  - "How do I prevent the crawler from visiting sections like /news or /archive?"
  - "Can I exclude administrative and login paths from analysis?"
actions:
  - open_project_settings
related_articles:
  - include-path-prefixes
  - remove-url-from-project-scope
last_reviewed: 2026-09-05
---

## Short answer

Excluding path prefixes instructs GEOlyse to skip entire directories, preventing the crawler from analyzing high-churn news feeds, calendar listings, user logins, or legacy archives.

## Steps

1. Open Project Settings and navigate to the **Crawl Scope** panel.
2. Locate the **Exclude Path Prefixes** configuration area.
3. Enter directory patterns you wish to bypass, such as `/news/`, `/events/`, or `/admin/`.
4. Enter each prefix on its own line to create separate matching rules across the site hierarchy.
5. Review the list to confirm that no core content sections are accidentally excluded.
6. Click **Save Changes** before launching your next analysis run.

## What happens next?

When the crawler encounters links that match any excluded prefix, it discards them immediately, preventing unnecessary HTML downloads and saving valuable LLM evaluation tokens.

## Important notes

- Exclusion rules take strict priority over automated link discovery and sitemap entries.
- Excluded paths never delete your project, prior completed runs, or other project data.
- Ensure that essential landing pages do not share an excluded prefix to avoid unintentional audit gaps.
