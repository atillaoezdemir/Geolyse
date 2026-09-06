---
id: clarity
version: 1
title: "Criterion 4: Readability & Formatting"
locale: en
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - what is clarity criterion
  - improve clarity score
  - content readability formatting
  - semantic html headings
keywords:
  - clarity
  - canonical criteria
  - readability
  - headings
  - formatting
  - typography
suggested_prompts:
  - "What does the Clarity score evaluate?"
  - "How do semantic headings affect my Clarity rating?"
  - "Can poor PDF formatting lower my Clarity score?"
actions:
  - open_geo_score
  - open_recommendations
related_articles:
  - score-criteria
  - coherence
  - pdf-recommendations
last_reviewed: 2026-09-05
---

## Short answer

Clarity evaluates the readability, syntactic simplicity, and structural formatting of your content, rewarding clean typography, semantic heading hierarchies, bulleted lists, and scannable text that AI parsers can easily digest.

## Steps

1. Select your project and open the **GEO Score tab**, then click **Clarity**.
2. Identify pages flagged for dense, unbroken text blocks, excessive jargon, or missing heading tags.
3. Structure your content with proper semantic HTML tags (H1, H2, H3) rather than stylized generic bold text.
4. Break lengthy paragraphs into bulleted lists, definition tables, and concise question-and-answer sections.
5. Verify that linked PDF documents contain selectable, machine-readable text layers rather than unsearchable image scans.

## What happens next?

High Clarity enables AI scrapers to segment and summarize your key messages accurately without misinterpreting headers as body text or losing context within complex tables.

## Important notes

- Generative models prioritize well-structured, scannable text over convoluted academic jargon when answering user questions.
- Scanned PDFs lacking an OCR text layer receive near-zero Clarity scores because automated parsers cannot read their content.
- Using concise topic sentences at the beginning of each paragraph dramatically enhances both human readability and machine comprehension.
