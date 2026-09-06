---
id: page-audit-signals
version: 1
title: Page Machine-Readability Signals
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- check page readability signals
- inspect semantic markup
- audit json-ld schema
- verify machine parseability
keywords:
- audit signals
- machine readability
- semantic html
- schema markup
- json-ld
- heading hierarchy
suggested_prompts:
- Which machine-readability signals does GEOlyse evaluate?
- How does semantic HTML impact my page GEO score?
actions:
- open_research
related_articles:
- page-detail
- page-evidence
- page-score
last_reviewed: '2026-09-05'
---

## Short answer

Machine-readability signals assess how effectively generative search engines and LLM crawlers can parse, extract, and structure knowledge from an HTML page based on semantic markup and structured metadata.

## Steps

1. Open Research and navigate to Page Detail for any audited web page.
2. Select the Audit Signals tab to view structural and technical indicators.
3. Review the checklist evaluating heading hierarchy (H1 through H6 without skipped levels).
4. Check detection status for JSON-LD schemas (such as Course, EducationalOrganization, or Article).
5. Examine signal badges for tabular data structures, Open Graph tags, and text-to-boilerplate ratio.

## What happens next?

Addressing negative signals—such as adding missing JSON-LD schema or correcting disordered heading levels—enhances machine clarity and directly raises the Clarity and Citation criterion scores.

## Important notes

- Generative search engines rely heavily on clean semantic landmarks to extract direct answers without hallucination.
- Tables with defined headers provide high citation value for degree prerequisites and fee schedules.
- Pages lacking semantic structure risk having critical academic facts omitted from AI search overviews.
