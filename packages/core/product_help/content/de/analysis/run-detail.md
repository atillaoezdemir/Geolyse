---
id: run-detail
version: 1
title: Laufdetails und Stufen-Telemetrie prüfen
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Laufdetails ansehen
  - Pipeline-Ausführung prüfen
  - Stufen-Metriken und Zähler
  - Laufprotokolle analysieren
keywords:
  - Laufdetails
  - Telemetrie
  - Stufenmetriken
  - Zähler
  - Laufprotokolle
  - Ausführungsanalyse
  - Prefect
suggested_prompts:
  - "Wie rufe ich detaillierte Telemetriedaten eines Laufs auf?"
  - "Welche Informationen bietet die Detailansicht eines Laufs?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - pipeline-status
  - analysis-history
  - pipeline-run-id
last_reviewed: 2026-09-05
---

## Short answer

Die Detailansicht eines Laufs liefert umfassende Diagnose- und Telemetriedaten zu einer bestimmten Pipeline-Ausführung aufgeschlüsselt nach Phasen, Fehlern und Verarbeitungszählern.

## Steps

1. Navigieren Sie zur Analysehistorie Ihres Projekts.
2. Klicken Sie auf den gewünschten Ausführungseintrag, um die Detailansicht zu öffnen.
3. Prüfen Sie die Kopfzeile mit der Pipeline-Run-UUID, Gesamtlaufzeit und aktuellem Status.
4. Begutachten Sie die fünf Stufenkarten mit Start- und Endzeitpunkten sowie Phasen-Badges.
5. Sichten Sie den Telemetriebereich für erfasste URL-Zahlen, verarbeitete PDFs und Bewertungslogs.

## What happens next?

GEOlyse lädt den vollständigen Zustandsbericht zur angegebenen Pipeline-Run-ID. Die Oberfläche visualisiert den Ablauf durch Discovery, Extraktion, PDF-Verarbeitung, LLM-Bewertung und Synthese. Für jede Stufe sehen Sie detaillierte Kennzahlen wie gefundene Links, bereinigte Textfassungen, OCR-Einsätze und bewertete Einzelseiten. Sollte während einer Phase ein Fehler auftreten, werden bereinigte Fehlermeldungen und Diagnosesteckbriefe direkt auf der betroffenen Stufenkarte dargestellt.

## Important notes

- Bei laufenden Analysen aktualisieren sich die Daten der Stufenkarten automatisch über Hintergrundabfragen.
- Tritt ein Fehler auf, markiert die Detailansicht exakt die abbruchverursachende Stufe zur schnellen Fehlerbehebung.
- Aktionen zum Abbrechen aktiver Läufe oder Wiederholen fehlgeschlagener Versuche stehen direkt bereit.
- Gespeicherte Telemetriedaten erleichtern Performance-Prüfungen und administrative Ursachenanalysen.
