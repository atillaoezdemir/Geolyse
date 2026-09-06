---
id: page-evidence
version: 1
title: Page Factual Evidence and Quotes
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- view page evidence
- check factual claims
- inspect ai citation quotes
- verify data grounding
keywords:
- evidence
- factual quotes
- data grounding
- claims
- citations
- verifiable facts
suggested_prompts:
- Where does GEOlyse show extracted evidence quotes for a page?
- How does factual evidence affect the page score?
actions:
- open_research
related_articles:
- page-detail
- page-audit-signals
- page-score
last_reviewed: '2026-09-05'
---

## Short answer

The Factual Evidence view isolates the verified facts, quantitative statistics, official references, and authoritative excerpts that the AI evaluation stage extracted from the web page text.

## Steps

1. Navigate to Research and open Page Detail for the URL you want to audit.
2. Select the Factual Evidence tab to examine extracted quotations.
3. Review verified facts highlighted in green, such as application deadlines, ECTS credits, and faculty credentials.
4. Examine ungrounded assertions highlighted in amber, which lack quantitative backing or official citation.
5. Inspect the evidence density score representing the ratio of factual claims to general promotional text.

## What happens next?

Adding verifiable statistics, named academic leadership, and official document references to pages with low evidence density significantly elevates the page's Evidence and Authority criteria.

## Important notes

- Generative search engines prioritize authoritative content containing verifiable empirical proof over marketing prose.
- Each extracted quote includes its character location within the raw text snapshot for quick verification.
- High evidence density is the single strongest factor in earning direct AI search summary citations.
