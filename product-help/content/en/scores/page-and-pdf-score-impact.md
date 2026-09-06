---
id: page-and-pdf-score-impact
version: 1
title: Weighting and Score Impact of Pages and PDFs
locale: en
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - page and pdf score impact
  - how do pdfs affect geo score
  - asset weighting in overall score
  - pdf evaluation impact
keywords:
  - pdf impact
  - page weighting
  - asset balance
  - chunk scoring
  - ocr
  - document evaluation
suggested_prompts:
  - "How do PDF documents influence my overall GEO Score?"
  - "Are HTML web pages weighted more heavily than PDFs?"
  - "Why did an unreadable PDF pull down my project rating?"
actions:
  - open_geo_score
  - open_recommendations
related_articles:
  - page-recommendations
  - pdf-recommendations
  - understand-geo-score
last_reviewed: 2026-09-05
---

## Short answer

Both HTML web pages and parsed PDF documents contribute directly to your composite GEO Score, with asset weighting determined by content depth, extracted chunk volume, and document relevance to user search queries.

## Steps

1. In your project dashboard, open the **GEO Score tab** and locate the **Asset Contribution** panel.
2. Review the comparative score cards for HTML Pages versus PDF Documents.
3. Check the total number of evaluated HTML pages compared to the number of parsed and OCR-processed PDF files.
4. Identify underperforming PDF assets that lack selectable text or contain untagged tables.
5. Prioritize remediating high-traffic module handbooks, examination regulations, and admissions brochures that carry substantial evaluation weight.

## What happens next?

Optimizing both HTML and PDF assets ensures that AI engines retrieving institutional brochures or course handbooks encounter machine-readable, authoritative text.

## Important notes

- In academic environments, PDFs often house critical factual evidence (curricula, prerequisites, fee tables) and thus carry high evaluation weight.
- A single corrupted or non-OCR scanned PDF can significantly reduce Clarity and Evidence scores across the entire project.
- The pipeline processes PDFs through dedicated text extraction and OCR stages before submitting chunks to multi-criteria LLM evaluation.
