---
id: pdf-processing-stage
version: 1
title: "Stufe 3: PDF-Verarbeitung und Texterkennung (OCR)"
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Wie werden PDFs verarbeitet
  - PDF OCR Stufe
  - PDF-Textextraktion
  - Gescannte Dokumente verarbeiten
keywords:
  - PDF-Verarbeitung
  - OCR
  - Texterkennung
  - Dokumentenanalyse
  - Gescannte PDFs
  - Schrifterkennung
suggested_prompts:
  - "Wie extrahiert GEOlyse Text aus PDF-Dokumenten?"
  - "Führt die Pipeline eine OCR bei gescannten PDFs durch?"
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

Stufe 3 (PDF-Verarbeitung) lädt verlinkte PDF-Dokumente herunter, extrahiert digitale Texte und führt bei gescannten Seiten eine optische Zeichenerkennung (OCR) durch.

## Steps

1. Stellen Sie vor dem Start sicher, dass die PDF-Verarbeitung in den Projekteinstellungen aktiviert ist.
2. Starten Sie die Analyse und öffnen Sie die Detailansicht in der Analysehistorie.
3. Beobachten Sie die Aktivierung von Stufe 3 im Anschluss an die HTML-Extraktion.
4. Prüfen Sie die Dokumentenzähler für heruntergeladene, verarbeitete und per OCR analysierte Dateien.
5. Rufen Sie nach Abschluss den Recherche-Bereich auf, um Befunde und Textauszüge der analysierten PDFs einzusehen.

## What happens next?

Die Pipeline lädt alle auf den Webseiten verlinkten PDF-Dokumente bis zum eingestellten Dokumentenlimit herunter. Bei nativen digitalen PDFs werden Textschichten und Paragraphen direkt ausgelesen und strukturiert gespeichert. Enthält ein Dokument gescannte Seiten, mangelhafte Textschichten oder grafische Tabellen, kommt die integrierte Tesseract-OCR-Engine zum Einsatz. Die bereinigten Dokumententexte, Metadaten und Zitate werden in der Datenbank abgelegt und fließen anschließend in die LLM-Bewertungsstufe ein.

## Important notes

- Gescannte Dokumente mit intensiver OCR-Nutzung beanspruchen deutlich mehr Rechenzeit als rein digitale Text-PDFs.
- Passwortgeschützte oder übermäßig große Dateien oberhalb der Schwellenwerte werden übersprungen.
- Falls Ihre Website keine PDFs nutzt oder schnelle Durchläufe gewünscht sind, kann die Stufe in den Einstellungen deaktiviert werden.
- Extrahierte PDF-Texte werden anhand derselben sechs Kriterien bewertet wie gewöhnliche HTML-Seiten.
