---
id: page-detail
version: 1
title: Page Detail Inspection
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- inspect single page
- view page criteria scores
- check parsed html content
- examine page audit details
keywords:
- page detail
- url inspection
- criteria scores
- content snapshot
- metadata
- forensic audit
suggested_prompts:
- How do I view the detailed audit of a specific page?
- What information is shown on the Page Detail screen?
actions:
- open_research
related_articles:
- page-findings-overview
- page-audit-signals
- page-evidence
last_reviewed: '2026-09-05'
---

## Short answer

Page Detail provides an in-depth diagnostic view for an individual web URL, displaying its extracted text snapshot, canonical metadata, scores across the 6 canonical criteria, detected readability signals, and associated PDF links.

## Steps

1. Open the Research tab and select Page Findings.
2. Click on the specific URL row you wish to examine in detail.
3. Inspect the summary card showing canonical URL, page title, word count, and composite GEO score.
4. Navigate across the sub-tabs: Criteria Breakdown, Audit Signals, Factual Evidence, and Linked PDFs.
5. Review the extracted content snapshot to verify what text the AI evaluation model processed.

## What happens next?

Identified content gaps or weak citation signals can be remediated directly on your CMS. Re-running the analysis pipeline will re-evaluate the page and refresh all diagnostic indicators.

## Important notes

- The content snapshot displays sanitized body text after stripping boilerplate headers, navigation bars, and footers.
- Scores for Coverage, Evidence, Coherence, Clarity, Authority, and Citation are individually weighted on this screen.
- Copilot can answer questions about specific page findings when opened from within the project scope.
