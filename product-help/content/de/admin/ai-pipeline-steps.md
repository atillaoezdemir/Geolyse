---
id: ai-pipeline-steps
version: 1
title: Konfiguration von Schritten und Ausführungsphasen der KI-Pipeline
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - pipeline-schritte konfigurieren
  - pipeline-phasen anzeigen
  - analyse-workflow verwalten
  - auswertungsstufen prüfen
keywords:
  - pipeline-schritte
  - stufen
  - discovery
  - extraktion
  - ocr
  - synthese
suggested_prompts:
  - "Aus welchen Schritten besteht die GEOlyse-Analyse-Pipeline?"
  - "Wie werden Auswertungsstufen konfiguriert?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-overview
  - enable-or-disable-pipeline-step
  - force-ai-evaluation
last_reviewed: 2026-09-05
---

## Short answer
Die GEOlyse-Analyse-Pipeline verarbeitet Web-Inhalte in fünf aufeinanderfolgenden Phasen: Discovery, Content-Extraktion, PDF-Verarbeitung & OCR, LLM-Evaluation und Synthese. Die Schritte-Ansicht zeigt Ausführungsoptionen, Timeouts und Batch-Größen jeder Phase.

## Steps
1. Öffnen Sie KI-Pipeline-Admin über das Hauptmenü.
2. Wechseln Sie zum Reiter Stufen, um die fünf Pipeline-Phasen einzusehen.
3. Kontrollieren Sie die Discovery-Einstellungen für Sitemap-Crawling und Link-Erkennung.
4. Überprüfen Sie die HTML-Extraktionsparameter für Boilerplate-Bereinigung und Markdown-Erzeugung.
5. Prüfen Sie die PDF-Verarbeitung und OCR-Rückfallregeln für akademische Dokumente.
6. Kontrollieren Sie Batch-Grenzen der LLM-Evaluation sowie die Gewichtung der abschließenden Synthese.

## What happens next?
Wird eine Analyse im Projektverlauf oder per Copilot gestartet, steuert Prefect den Ablauf durch diese Stufen. Jeder Schritt speichert Zwischenergebnisse in der Datenbank, bevor die nächste Phase beginnt.

## Important notes
Jede Stufe baut auf den Ergebnissen der vorherigen Stufe auf. Die LLM-Evaluation setzt beispielsweise sauberes Markdown aus der Extraktion voraus. Die Kernreihenfolge der Stufen ist fixiert, um Datenintegrität zu garantieren.
