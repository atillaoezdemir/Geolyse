---
id: benchmark-member-settings
version: 1
title: Benchmark Member Settings and Overrides
locale: en
visibility: authenticated
contexts:
  - benchmarks
intents:
  - configure benchmark member settings
  - cluster member overrides
  - adjust member crawl parameters
  - customize member scope
keywords:
  - member settings
  - cluster overrides
  - crawl scope
  - url limits
  - isolated configuration
  - membership
suggested_prompts:
  - "Do member settings in a benchmark change the main project settings?"
  - "What parameters can be overridden for a benchmark member?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-member-crawl-scope
  - benchmark-member-limits
  - add-project-to-benchmark
last_reviewed: 2026-09-05
---

## Short answer

Benchmark Member Settings allow you to define cluster-specific crawl scopes, path prefixes, and limits for each member university. These overrides apply strictly during benchmark runs and never modify the parent project's global settings.

## Steps

1. Open the benchmark cluster and enter Cluster Settings.
2. Locate the member institution you want to configure and click Edit Member Config.
3. Adjust member-specific fields: Website URL, Allowed Hosts, Include Path Prefixes, Exclude Path Prefixes, and URL limits.
4. Click Save Configuration to apply the cluster overrides.

## What happens next?

When benchmark analyses are triggered, the crawler evaluates the institution strictly against these custom path and URL constraints, ensuring a scoped, apples-to-apples comparison across all member universities.

## Important notes

- Member overrides reside in the cluster membership entity, keeping the shared project record pristine.
- A university can be scoped to its Computer Science faculty in one cluster and to its Engineering faculty in another.
- Available overrides include website URL, allowed hosts, include/exclude path prefixes, max URLs, max depth, and max PDFs.
