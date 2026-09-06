---
id: recommendations-overview
version: 1
title: Recommendations Dashboard and Optimization Guidance
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - view recommendations
  - what are recommendations
  - how to use findings
  - fix project recommendations
keywords:
  - recommendations
  - tasks
  - action items
  - optimization
  - findings
  - resolution rate
suggested_prompts:
  - "What are recommendations in GEOlyse?"
  - "How do I navigate the Recommendations dashboard?"
  - "Where can I find quick wins for my project?"
actions:
  - open_recommendations
  - open_tasks
related_articles:
  - recommendation-priority
  - recommendation-status
  - sorting-and-filtering
last_reviewed: 2026-09-05
---

## Short answer

The Recommendations dashboard provides an actionable backlog of AI-evaluated improvements discovered during pipeline runs, organized by affected URLs, issue priorities, and canonical criteria to systematically boost your generative search engine visibility.

## Steps

1. Select your project and click on the **Recommendations tab** from the sidebar navigation.
2. Review top-level metrics: total fetched pages, pages requiring action, open recommendations, and your overall resolution rate.
3. Switch between view tabs: **All**, **Quick Wins & High Priority**, **Needs Attention**, **Needs Verification**, and **Resolved Archive**.
4. Click on any URL accordion to expand its specific recommendations, diagnostic rationale, and suggested copy snippets.
5. Click **AI Solution Assistant** to inspect generated remediation steps and code snippets ready for insertion into your CMS.

## What happens next?

Addressing items in this view eliminates factual and structural weaknesses, paving the way for higher criterion scores upon your next analysis run.

## Important notes

- Every recommendation links directly to the specific web page or PDF document where the issue was detected during LLM evaluation.
- Recommendations directly influence your 0–100 GEO Score; completing High Priority tasks produces the fastest score recovery.
- Completed and dismissed items move to the Resolved Archive tab, preserving full audit history without cluttering your active work queue.
