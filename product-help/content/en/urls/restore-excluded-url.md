---
id: restore-excluded-url
version: 1
title: Restoring Excluded URLs
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - restore excluded url
  - unexclude url
  - re-enable page for crawl
  - include previously excluded page
keywords:
  - restore url
  - re-enable url
  - unexclude
  - crawl scope
  - scope recovery
  - included list
suggested_prompts:
  - "How do I restore a URL that was previously excluded from analysis?"
  - "Where can I see all currently excluded URLs for my project?"
actions:
  - open_project_settings
related_articles:
  - remove-url-from-project-scope
  - url-scope-overview
last_reviewed: 2026-09-05
---

## Short answer

Restoring an excluded URL clears its exclusion status, allowing GEOlyse's crawler to discover, fetch, and evaluate the page during subsequent pipeline runs.

## Steps

1. Open your project and navigate to the **Settings** tab.
2. Select the **Crawl Scope** view.
3. Filter the URL scope table by the **Excluded** status tab or locate the Excluded URLs list.
4. Find the specific web page or document address you want to re-enable.
5. Click the **Restore** or **Include** button beside the URL record.
6. Click **Save Changes** to update the crawl configuration.

## What happens next?

The address is returned to the active candidate pool. During the next analysis execution, the crawler will fetch the page, extract text, and compute updated criterion scores.

## Important notes

- Restoring a URL does not launch an immediate crawl; you must trigger a new analysis run to generate fresh findings.
- If the restored URL is blocked by a global path exclusion rule or robots.txt, it will still be skipped by the crawler.
- Restoring URLs does not alter or delete existing project data.
