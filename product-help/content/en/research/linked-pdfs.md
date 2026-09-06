---
id: linked-pdfs
version: 1
title: Tracking Linked PDF Documents
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- find linked pdfs
- track pdf links on pages
- see which pages link to a pdf
- inspect discovered documents
keywords:
- linked pdfs
- document discovery
- anchor text
- parent urls
- syllabi
- regulations
suggested_prompts:
- How does GEOlyse track PDFs linked from web pages?
- Where can I see which pages link to an academic PDF?
actions:
- open_research
related_articles:
- pdf-library
- pdf-detail
- page-detail
last_reviewed: '2026-09-05'
---

## Short answer

Linked PDFs are institutional documents—such as module catalogs, examination regulations, and study guides—discovered through hyperlinks on crawled web pages and mapped back to their parent URLs.

## Steps

1. Navigate to Research and select Page Detail for any audited landing page.
2. Scroll down to the Linked Documents section to view all PDF files referenced on that page.
3. Review the link anchor text, destination URL, and current ingestion status for each document.
4. Alternatively, open the PDF Library and check the Discovered On column to trace referring pages.
5. Click on any linked PDF entry to view its standalone document audit sheet.

## What happens next?

Discovered PDFs are queued for downloading, text extraction, and OCR analysis in pipeline Stage 3, ensuring their contents contribute to the project's overall knowledge index.

## Important notes

- PDFs linked via JavaScript event handlers or hidden behind login forms cannot be discovered automatically.
- Descriptive anchor text (e.g., 'Master of Science Examination Regulations 2026') aids topic mapping.
- If a linked PDF returns a 404 error, an broken-document alert is generated in Recommendations.
