---
id: dashboard-customization
version: 1
title: Customizing Dashboard Layouts and Widgets
locale: en
visibility: authenticated
contexts:
  - global
  - dashboard
intents:
  - how to customize dashboard widgets
  - customize dashboard
  - toggle edit mode on dashboard
  - resize and reorder dashboard cards
  - add and remove dashboard widgets
keywords:
  - customization
  - customize dashboard
  - edit mode
  - widgets
  - drag and drop
  - resize
  - localstorage
  - layout
suggested_prompts:
  - "How do I add or remove widgets on my dashboard?"
  - "How does dashboard layout saving work?"
actions:
  - open_dashboard
related_articles:
  - dashboard-overview
  - platform-navigation
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse provides a dynamic CustomizableDashboard engine that lets administrators tailor card layouts, widget selections, and dimensions across global, project, and benchmark scopes.

## Steps

1. Click the Edit Mode toggle button located in the top-right header of any customizable dashboard screen.
2. Reorder cards by dragging and dropping them to desired grid coordinates using the card grab handles.
3. Resize cards along width and height dimensions using interactive 2D corner drag handles to adjust span.
4. Click Add Widget to open the widget selection modal and choose from available metric, chart, or list cards.
5. Remove unwanted cards using the trash icon on the widget frame, then click Done to save your changes.

## What happens next?

Your layout configuration is immediately saved to browser localStorage scoped to the active view (Global Dashboard, Project Overview, or Benchmark view), preserving your arrangement across sessions.

## Important notes

- Dashboard customization state is saved per browser in localStorage; clearing browser site storage resets layouts to factory defaults.
- Each operational scope maintains an independent layout, allowing distinct widget configurations for global and project views.
- Built-in reset controls allow you to restore the canonical default dashboard arrangement at any time with a single click.
