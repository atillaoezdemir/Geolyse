---
id: pdf-ocr
version: 1
title: PDF Optical Character Recognition (OCR)
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- pdf ocr extraction
- scanned document processing
- optical character recognition
- extract text from scanned pdf
keywords:
- ocr
- optical character recognition
- scanned pdfs
- text extraction
- image recognition
- academic papers
suggested_prompts:
- How does GEOlyse perform OCR on scanned PDF files?
- Why does OCR take longer during analysis runs?
actions:
- open_research
related_articles:
- pdf-processing-status
- pdf-evaluation
- pdf-content-snapshots
last_reviewed: '2026-09-05'
---

## Short answer

GEOlyse includes an automated OCR pipeline that extracts machine-readable text from scanned, image-based, or non-selectable academic PDFs, converting raster images into structured markdown for AI evaluation.

## Steps

1. Open Research and select PDF Library to locate scanned documents.
2. Identify documents marked with the OCR Processed badge in the processing table.
3. Click on a document to open PDF Detail and inspect the OCR Quality score.
4. Switch to Content Snapshots to verify that scanned text, headings, and tables were recognized properly.
5. Check diagnostic warnings for low-resolution pages or garbled character substitutions.

## What happens next?

The synthesized plain text from OCR is forwarded directly to Stage 4 LLM evaluation, allowing historical examination regulations and scanned course handbooks to contribute to institutional GEO scores.

## Important notes

- Digital-native PDFs with selectable text bypass the OCR stage, accelerating analysis processing times.
- Scanned documents with skewed text or resolutions below 150 DPI produce lower OCR confidence scores.
- Replacing legacy scans with searchable, accessible PDF documents significantly boosts the Clarity criterion.
