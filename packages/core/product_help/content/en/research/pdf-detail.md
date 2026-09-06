---
id: pdf-detail
version: 1
title: PDF Detail Audit View
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- inspect single pdf
- view pdf audit details
- check pdf evaluation scores
- examine pdf metadata
keywords:
- pdf detail
- document audit
- page count
- ocr result
- criteria scores
- metadata
suggested_prompts:
- What metrics are available in the PDF Detail screen?
- How do I inspect evaluation scores for a specific PDF?
actions:
- open_research
related_articles:
- pdf-library
- pdf-evaluation
- pdf-content-snapshots
last_reviewed: '2026-09-05'
---

## Short answer

PDF Detail provides an exhaustive diagnostic view for a specific document, presenting technical metadata, OCR conversion outputs, extracted text snippets, and multi-criteria AI evaluation scores across the 6 canonical dimensions.

## Steps

1. Open the Research hub and navigate to the PDF Library tab.
2. Click on the title or filename of the document you want to audit in depth.
3. Inspect the metadata card displaying page count, file size, SHA checksum, and discovery landing URL.
4. Review the criteria breakdown card evaluating Coverage, Evidence, Coherence, Clarity, Authority, and Citation.
5. Switch to Content Snapshots to view extracted plain text and verify data integrity.

## What happens next?

If the document exhibits low clarity or unreadable scanned pages, recommendations are automatically generated to upload digital-native PDFs with structured table headers. Re-running the pipeline refreshes these evaluations.

## Important notes

- Academic PDFs with embedded vector text process faster and score higher than scanned image documents.
- The SHA checksum ensures identical document versions are not redundantly re-evaluated across pipeline runs.
- Copilot can reference specific PDF findings when answering diagnostic questions in project scope.
