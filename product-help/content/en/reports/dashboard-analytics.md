---
id: dashboard-analytics
version: 1
title: Report and Dashboard Analytics
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - view dashboard analytics
  - customize report widgets
  - analyze score distributions
  - configure analytics cards
keywords:
  - analytics
  - customizable dashboard
  - widgets
  - score distribution
  - radar chart
  - localStorage layout
suggested_prompts:
  - "How do I customize the analytics dashboard for a project?"
  - "Are customized dashboard widget layouts saved automatically?"
actions:
  - open_reports
  - open_geo_score
related_articles:
  - project-score-history
  - reports-overview
  - benchmark-analytics
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse features a customizable analytics dashboard powered by the CustomizableDashboard engine. You can toggle edit mode, add or remove widgets from the catalog, resize cards in two dimensions, drag and drop elements, and persist layouts locally.

## Steps

1. Navigate to the Project Overview or Reports analytics screen.
2. Click the Edit Layout button in the upper corner to activate dashboard edit mode.
3. Use the Widget Catalog drawer to add charts such as Criteria Radar, Score Evolution, or Crawl Velocity.
4. Drag cards to rearrange positions and grab card corners to resize widgets in two dimensions.
5. Click Save Layout to exit edit mode and persist your layout in browser localStorage.

## What happens next?

Your tailored layout renders immediately and remains active whenever you revisit this project in your current browser. Widgets dynamically refresh with metrics from the latest completed analysis run.

## Important notes

- Dashboard customization uses browser localStorage; different browsers or cleared storage will revert to the default layout.
- Available widgets include the Six Canonical Criteria Radar, Page Score Distribution, and Recommendation Progress.
- Clicking Reset to Default restores the standard institutional layout at any time.
