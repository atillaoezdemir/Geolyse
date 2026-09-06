---
id: empty-analysis-results
version: 1
title: Troubleshooting Unpopulated Project Scores
locale: en
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - no results yet
  - scores not showing
  - empty project dashboard
  - missing geo score
keywords:
  - empty state
  - no results
  - missing score
  - initial run
  - dashboard
  - first audit
suggested_prompts:
  - "Why are all my project scorecards showing dashes?"
  - "How do I generate initial results for a new project?"
actions:
  - open_history
  - open_dashboard
related_articles:
  - analysis-failed
  - slow-analysis
  - report-not-ready
last_reviewed: 2026-09-05
---

## Short answer
When a new project is created, all scorecards, criteria radar charts, and recommendation lists display empty state placeholders until the first full pipeline analysis completes successfully.

## Steps
1. Open the project overview page and notice the empty state banners showing dashes ("--") for overall GEO scores.
2. Check the project status badge to confirm that the project is marked Active rather than Inactive.
3. Click the Start Analysis button displayed on the overview card or navigate to Analysis History.
4. Verify your crawl parameters, such as allowed domains and maximum URL limits.
5. Launch the analysis run and monitor the progress bar as it moves through Discovery and Evaluation stages.
6. Refresh the page once the run reaches Completed status.

## What happens next?
Upon completion of the Synthesis stage, aggregate GEO scores are computed and written to database tables. Scorecards, criteria breakdowns, page findings, and formal report buttons immediately populate with live data.

## Important notes
If an audit was started but scores remain empty, visit Analysis History to confirm whether the run failed or was cancelled before reaching stage 5. Completed audits are strictly required before analytics dashboards can render.
