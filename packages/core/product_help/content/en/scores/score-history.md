---
id: score-history
version: 1
title: Tracking Score History and Progress Trends
locale: en
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - track score history
  - view historical progress
  - score evolution over time
  - compare previous runs
keywords:
  - score history
  - timeline
  - trend graph
  - progress
  - historical runs
  - audit trail
suggested_prompts:
  - "Where can I see the historical score trend for my project?"
  - "How do I compare my current score against past audits?"
  - "Can I see criterion scores from earlier analysis runs?"
actions:
  - open_history
  - open_geo_score
related_articles:
  - score-change
  - score-update-timing
  - geo-score-overview
last_reviewed: 2026-09-05
---

## Short answer

Score History tracks the longitudinal evolution of your project's composite GEO Score and individual criteria ratings across all completed pipeline runs, providing an audit trail of your optimization efforts.

## Steps

1. Open your project dashboard and navigate to the **Analysis History tab** or select **Score History** from the GEO Score view.
2. Examine the interactive timeline chart displaying composite scores plotted across previous audit dates.
3. Click on any historical pipeline run node to view the full criteria breakdown captured at that specific point in time.
4. Compare score trends against milestones, such as major website redesigns or recommendation remediation sprints.
5. Export historical audit data via the Reports tab for stakeholder presentations and executive reporting.

## What happens next?

Reviewing historical curves demonstrates return on investment for content optimization sprints and pinpoints exactly when architectural regressions occurred.

## Important notes

- Every point on the history timeline corresponds to a completed pipeline run that successfully finished Stage 5 (Synthesis).
- Failed, cancelled, or aborted runs do not generate historical score points and are excluded from trend calculations.
- Historical data is permanently retained within your project workspace and cannot be overwritten by subsequent analyses.
