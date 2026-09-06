---
id: pdf-library
version: 1
title: PDF Document Library
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- view pdf library
- browse project pdfs
- filter audited documents
- check pdf catalog
keywords:
- pdf library
- documents
- catalogs
- handbooks
- processing status
- document inventory
suggested_prompts:
- Where can I find all PDFs audited in my project?
- How do I filter documents in the PDF Library?
actions:
- open_research
related_articles:
- linked-pdfs
- pdf-detail
- pdf-processing-status
last_reviewed: '2026-09-05'
---

## Short answer

The PDF Library is the central document repository within Research where all academic handbooks, curriculum regulations, and official PDF publications discovered across the project are cataloged and managed.

## Steps

1. Navigate to the Research area of your project and click the PDF Library tab.
2. Review the catalog table listing document titles, filenames, page counts, file sizes, and statuses.
3. Filter documents using the status dropdown (All, Downloaded, OCR Processed, Evaluated, Failed).
4. Search for specific course names or examination terms using the keyword search input.
5. Click on any document record to open its dedicated PDF Detail inspection drawer.

## What happens next?

Examining a document in the PDF Library lets you review OCR extraction quality, verified factual citations, and evaluation ratings across the 6 canonical criteria.

## Important notes

- In university environments, vital curriculum rules often exist solely inside PDF files rather than HTML pages.
- Documents failing during download or parsing can be diagnosed directly using the processing status column.
- The PDF Library retains historical records across successive pipeline runs for continuous monitoring.
