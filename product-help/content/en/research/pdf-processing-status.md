---
id: pdf-processing-status
version: 1
title: PDF Processing Lifecycle Statuses
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- check pdf processing status
- pdf ingestion states
- why pdf is pending ocr
- pdf lifecycle stages
keywords:
- processing status
- pdf lifecycle
- discovered
- ocr pending
- evaluated
- failed
suggested_prompts:
- What do the different PDF processing statuses mean?
- Why is a PDF stuck in OCR processing?
actions:
- open_research
related_articles:
- pdf-library
- pdf-ocr
- pdf-detail
last_reviewed: '2026-09-05'
---

## Short answer

PDF processing statuses track documents through their ingestion lifecycle: Discovered, Downloading, Queued for OCR, OCR Running, Extracted, Evaluated, and Failed.

## Steps

1. Open Research and select the PDF Library tab.
2. Locate the Status column displaying colored state badges next to each document.
3. Filter by Queued for OCR or OCR Running to inspect documents undergoing optical recognition.
4. Filter by Failed to identify documents that could not be downloaded or parsed.
5. Hover over any status badge to view detailed timestamp and error log summaries.

## What happens next?

Once OCR and text extraction complete, documents automatically transition to Evaluated status, after which criteria scores appear in the PDF Detail view and aggregate into the GEO score.

## Important notes

- Documents protected by passwords or corrupted file headers are flagged as Failed without halting the pipeline.
- Very large PDF documents (over 100 pages) may take several minutes in OCR Running status.
- Failed documents can be investigated and re-analyzed after resolving hosting or permission blocks.
