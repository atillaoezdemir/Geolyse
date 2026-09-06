---
id: pdf-ocr
version: 1
title: PDF-Texterkennung (OCR)
locale: de
visibility: authenticated
contexts:
- projects
- research
intents:
- pdf ocr erkennung
- gescannte dokumente verarbeiten
- optische zeichenerkennung
- text aus gescanntem pdf extrahieren
keywords:
- ocr
- texterkennung
- gescannte pdfs
- textextraktion
- bilderkennung
- prüfungsordnungen
suggested_prompts:
- Wie führt GEOlyse OCR bei gescannten PDF-Dateien durch?
- Warum dauert die OCR-Verarbeitung während der Analyse länger?
actions:
- open_research
related_articles:
- pdf-processing-status
- pdf-evaluation
- pdf-content-snapshots
last_reviewed: '2026-09-05'
---

## Short answer

GEOlyse nutzt eine integrierte OCR-Pipeline, um maschinenlesbaren Text aus gescannten oder bildbasierten akademischen PDFs zu extrahieren und in strukturiertes Markdown für die KI-Bewertung zu überführen.

## Steps

1. Öffnen Sie Research und wählen Sie die PDF-Bibliothek.
2. Achten Sie auf Dokumente mit der Kennzeichnung OCR verarbeitet in der Tabelle.
3. Klicken Sie auf ein Dokument, um im PDF-Detail den OCR-Qualitätswert einzusehen.
4. Wechseln Sie zu Inhalts-Snapshots, um die Genauigkeit von Texten, Überschriften und Tabellen zu prüfen.
5. Prüfen Sie Warnhinweise zu niedriger Bildauflösung oder unleserlichen Zeichen.

## What happens next?

Der per OCR extrahierte Text wird direkt an Stage 4 der LLM-Evaluation übergeben, sodass auch historische Prüfungsordnungen voll in die Gesamtbewertung einfließen.

## Important notes

- Dokumente mit eingebettetem Vektor-Text überspringen den OCR-Schritt und werden deutlich schneller verarbeitet.
- Schief gescannte Vorlagen oder Auflösungen unter 150 DPI verringern die Erkennungsgenauigkeit.
- Das Ersetzen alter Scans durch barrierefreie digitale Original-PDFs verbessert die Note für Klarheit spürbar.
