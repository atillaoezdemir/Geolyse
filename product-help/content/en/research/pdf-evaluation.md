---
id: pdf-evaluation
version: 1
title: Evaluating Academic PDFs Against GEO Criteria
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- evaluate pdf criteria
- academic pdf scoring
- how pdfs are graded
- pdf geo evaluation
keywords:
- pdf evaluation
- academic criteria
- module handbooks
- accreditation
- coverage
- evidence
suggested_prompts:
- How does GEOlyse evaluate academic PDF documents?
- Which criteria are applied to syllabi and examination regulations?
actions:
- open_research
related_articles:
- pdf-detail
- pdf-ocr
- pdf-content-snapshots
last_reviewed: '2026-09-05'
---

## Short answer

Academic PDFs are evaluated by specialized LLM prompts against the 6 canonical GEO criteria, assessing factual precision, regulatory completeness, syllabus transparency, and authoritative institutional grounding.

## Steps

1. Navigate to Research and open PDF Library within your project.
2. Click on an evaluated document row to open its PDF Detail evaluation report.
3. Examine scores across Coverage (completeness of course data), Evidence (factual rules), and Authority (official stamps and signatures).
4. Review identified content gaps such as missing ECTS breakdowns, undefined examination prerequisites, or obsolete dates.
5. Compare the document's composite score against the project's overall PDF average.

## What happens next?

Evaluation findings automatically generate specific PDF recommendations, highlighting clauses and structural omissions that reduce generative search visibility.

## Important notes

- Generative AI engines rely heavily on official PDF regulations to answer nuanced student inquiries accurately.
- PDFs with clear headings, explicit credit hours, and clear course objectives score substantially higher.
- Evaluation results are cached by document hash and only recomputed when file contents change.
