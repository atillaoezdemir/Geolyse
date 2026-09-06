---
id: crawl-depth
version: 1
title: Understanding Crawl Depth
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - understand crawl depth
  - set crawl depth level
  - how deep does crawler go
  - link hop distance
keywords:
  - crawl depth
  - link hops
  - depth level
  - hierarchy traversal
  - hop distance
  - crawl scope
suggested_prompts:
  - "What does crawl depth mean in GEOlyse?"
  - "How does increasing crawl depth affect analysis duration?"
actions:
  - open_project_settings
related_articles:
  - crawl-limits
  - url-discovery
last_reviewed: 2026-09-05
---

## Short answer

Crawl depth specifies how many link hops away from the root URL seed the crawler is authorized to navigate during automated discovery.

## Steps

1. Open Project Settings and locate the **Crawl Parameters** section.
2. Find the **Max Crawl Depth** dropdown or numeric selector.
3. Select a depth level: Depth 0 audits only the root URL; Depth 1 audits the root and directly linked pages; Depth 2 or higher navigates deeper link hierarchies.
4. Consider your configured Maximum URLs limit when increasing depth to avoid exponential page discovery.
5. Click **Save Changes** to store your configuration.

## What happens next?

During URL discovery, the crawler tracks the shortest hop distance from the root seed for every link. Any candidate URL exceeding the depth threshold is skipped.

## Important notes

- Increasing crawl depth expands the potential candidate pool exponentially on large websites.
- Combine depth limits with include path prefixes to focus deep crawls strictly on key content directories.
- Adjusting crawl depth does not delete historical run findings or existing project records.
