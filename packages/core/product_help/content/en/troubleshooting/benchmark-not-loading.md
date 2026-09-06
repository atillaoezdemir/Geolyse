---
id: benchmark-not-loading
version: 1
title: Troubleshooting Benchmark Clusters That Fail to Load
locale: en
visibility: authenticated
contexts:
  - global
  - benchmarks
intents:
  - benchmark not loading
  - benchmark cluster error
  - missing benchmark data
  - benchmark comparison blank
keywords:
  - benchmark
  - cluster
  - loading error
  - comparison
  - deleted member
  - empty cluster
suggested_prompts:
  - "Why is my benchmark cluster page blank or failing to load?"
  - "How do I fix comparison errors in benchmark clusters?"
actions:
  - open_benchmarks
  - contact_support
related_articles:
  - project-not-visible
  - report-not-ready
  - contact-support
last_reviewed: 2026-09-05
---

## Short answer
Benchmark clusters fail to load when member projects have no completed audits, when network requests time out, or when cluster configuration references deleted project records.

## Steps
1. Navigate to the Benchmarks overview screen from the main sidebar.
2. Check the cluster card to confirm how many member projects belong to the group.
3. Click on the cluster; if a spinner persists or an error banner appears, check the browser console for network failures.
4. Click Edit Cluster to inspect the member list.
5. Verify that each member project is active and possesses at least one completed analysis run.
6. Remove any broken or un-audited projects, then click Save Cluster.
7. Refresh the benchmark analytics screen.

## What happens next?
The benchmark engine recalculates comparative rankings, criteria matrices, and curriculum matches across valid members, restoring the comparison dashboard.

## Important notes
Deleting a benchmark cluster never deletes member projects. Clusters function as non-destructive comparative groupings. Ensure all member projects have completed audits so cross-institution peer comparisons can calculate accurately.
