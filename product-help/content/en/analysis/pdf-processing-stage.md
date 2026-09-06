---
id: pdf-processing-stage
version: 1
title: "Stage 3: PDF Document Processing and OCR"
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - how are pdfs processed
  - pdf ocr stage
  - pdf text extraction
  - scanned document processing
keywords:
  - pdf processing
  - ocr
  - tesseract
  - document parsing
  - scanned pdf
  - optical character recognition
suggested_prompts:
  - "How does GEOlyse extract text from PDF documents?"
  - "Does the pipeline perform OCR on scanned PDFs?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - content-extraction-stage
  - llm-evaluation-stage
  - analysis-duration
last_reviewed: 2026-09-05
---

## Short answer

Stage 3 (PDF Processing) downloads linked PDF documents, extracts textual content from digital typography, and performs optical character recognition (OCR) on scanned pages.

## Steps

1. Ensure PDF processing is enabled within your project settings before triggering an audit.
2. Start an analysis run and monitor the Analysis History screen.
3. Observe Stage 3 (PDF Processing) activate following HTML content extraction.
4. Inspect the document processing counters to see how many PDFs are downloaded, parsed, or passed through OCR.
5. Access the Research tab after completion to review findings and extracted snippets from analyzed PDF files.

## What happens next?

The pipeline retrieves all PDF files referenced by pages crawled during extraction up to your configured document limit. For digital PDFs containing selectable typography, native text extraction streams paragraph content directly into structured document snapshots. When pages contain scanned imagery, low text density, or embedded image tables, the worker invokes an OCR engine (Tesseract) to recognize textual characters. Cleaned document texts, publication metadata, author citations, and section headings are stored for inclusion in Stage 4 LLM evaluation.

## Important notes

- Scanned documents requiring OCR processing significantly increase stage run times compared to digital text PDFs.
- Documents exceeding configured file size thresholds or protected by encryption passwords cannot be processed.
- If your project does not publish PDFs or you wish to expedite run times, PDF processing can be toggled off in settings.
- Extracted PDF content is evaluated against the same canonical GEO criteria applied to regular web pages.
