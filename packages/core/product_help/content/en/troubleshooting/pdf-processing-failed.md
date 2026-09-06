---
id: pdf-processing-failed
version: 1
title: Handling Unreadable and Corrupted PDF Documents
locale: en
visibility: authenticated
contexts:
  - project
  - research
intents:
  - pdf processing failed
  - unreadable pdf document
  - corrupt pdf file
  - pdf ocr error
keywords:
  - pdf
  - failed
  - corrupt
  - password-protected
  - ocr
  - parsing
suggested_prompts:
  - "Why are certain PDF documents failing during analysis?"
  - "How do I fix unreadable or password-protected PDFs?"
actions:
  - open_research
  - open_ai_pipeline_admin
related_articles:
  - slow-analysis
  - analysis-failed
  - content-types-and-criteria
last_reviewed: 2026-09-05
---

## Short answer
Individual PDF documents fail processing during stage 3 if they are encrypted with password protection, contain corrupted binary data, or consist purely of low-resolution scanned pages when OCR is disabled.

## Steps
1. Navigate to the Research section of your project and open the PDF Library.
2. Filter the document list by status Failed to isolate problematic documents.
3. Click on a failed PDF entry to inspect the processing error log.
4. Check whether the file requires a password or contains un-rendered vector drawing streams.
5. Ensure the PDF file is publicly accessible and can be opened in standard desktop viewers without errors.
6. In AI Pipeline Admin, ensure PDF OCR Fallback is enabled so image-only scans can be converted to text.

## What happens next?
When problematic files are replaced with standard, unencrypted PDF versions on the web server, subsequent audit runs parse and evaluate them against academic criteria smoothly.

## Important notes
GEOlyse skips corrupted or password-protected PDFs to ensure the broader pipeline completes successfully. A failed PDF receives an evaluation status of Skipped/Failed and does not contribute positive signals to Authority or Evidence criteria scores.
