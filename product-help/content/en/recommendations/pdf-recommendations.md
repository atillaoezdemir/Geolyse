---
id: pdf-recommendations
version: 1
title: Optimizing PDF Documents for AI Search
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - pdf recommendations
  - optimize pdf documents
  - fix unreadable pdf files
  - academic pdf extractability
keywords:
  - pdf recommendations
  - document optimization
  - ocr
  - text extractability
  - handbooks
  - syllabi
suggested_prompts:
  - "How do I fix recommendations on PDF documents?"
  - "Why are scanned PDFs penalized by GEOlyse?"
  - "What makes a PDF document machine-readable for AI engines?"
actions:
  - open_recommendations
related_articles:
  - recommendations-overview
  - page-and-pdf-score-impact
  - clarity
last_reviewed: 2026-09-05
---

## Short answer

PDF recommendations address formatting, extractability, and metadata deficits in linked document assets—such as module catalogs, examination rules, and admission brochures—ensuring generative engines can parse and cite their text.

## Steps

1. Open the **Recommendations panel** and filter by document type or look for PDF badges in the URL list.
2. Inspect recommendations warning of non-extractable text, missing document titles, or unstructured data tables.
3. Open your source authoring tool (e.g., Word, LaTeX, or Acrobat) and export the document with an active digital text layer.
4. Ensure tables have explicit column headers and that headings follow standard hierarchical styles (Title, Heading 1, Heading 2).
5. Re-upload the improved PDF to your university web server under the identical URL.
6. Mark the task as Done in GEOlyse and schedule a project re-analysis.

## What happens next?

The pipeline's PDF processing stage extracts clean text chunks and table matrices, allowing the LLM evaluator to award full Evidence and Clarity points.

## Important notes

- Purely scanned image PDFs without OCR are virtually unreadable for generative crawlers and severely degrade project scores.
- Providing HTML summary pages that mirror PDF contents is a recommended best practice to maximize discovery speed.
- Retaining stable URLs for updated PDF handbooks prevents broken document references in generative search indexes.
