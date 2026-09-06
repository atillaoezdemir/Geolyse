---
id: llm-evaluation-stage
version: 1
title: "Stufe 4: Multikriterielle LLM-Bewertung"
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Wie die LLM-Bewertung funktioniert
  - KI-Bewertungsstufe
  - Bewertung kanonischer Kriterien
  - LLM-Scoring
keywords:
  - LLM-Bewertung
  - kanonische Kriterien
  - Coverage
  - Evidence
  - Authority
  - Scoring
  - Gemini
suggested_prompts:
  - "Wie bewertet das LLM Projektseiten und PDFs?"
  - "Welche Kriterien werden in der LLM-Phase geprüft?"
actions:
  - open_history
  - open_geo_score
  - open_recommendations
related_articles:
  - analysis-stages
  - synthesis-stage
  - pdf-processing-stage
last_reviewed: 2026-09-05
---

## Short answer

Stufe 4 (LLM-Bewertung) übermittelt bereinigte Web- und PDF-Texte an generative KI-Modelle, um die Inhalte anhand der sechs kanonischen GEO-Kriterien zu analysieren.

## Steps

1. Starten Sie die Analyse und öffnen Sie die laufende Ausführung in der Analysehistorie.
2. Wechseln Sie in die Detailansicht, um den Eintritt der Pipeline in Stufe 4 zu verfolgen.
3. Beobachten Sie den Zähler für bewertete Webseiten und analysierte PDF-Dokumente.
4. Überprüfen Sie das Protokoll auf automatisierte Wiederholungsversuche bei temporären Ratenbegrenzungen.
5. Begutachten Sie nach Abschluss die detaillierten Einzelkriterien auf Seitenebene im Recherche-Bereich.

## What happens next?

Die Pipeline fasst Inhalts-Snapshots in Batches zusammen und sendet strukturierte Bewertungsanfragen an das Gemini-Sprachmodell. Jede Seite und jedes Dokument wird systematisch anhand der sechs kanonischen Kriterien analysiert: Coverage, Evidence, Coherence, Clarity, Authority und Citation. Das Modell liefert strukturierte JSON-Ergebnisse mit Punktwerten (0 bis 100), Begründungen, extrahierten Quellennachweisen und identifizierten Lücken. Alle Einzelergebnisse werden fest mit dem aktuellen Pipelinelauf verknüpft.

## Important notes

- Für die LLM-Stufe müssen gültige API-Schlüssel in der Plattformkonfiguration hinterlegt sein.
- Größere Seitenmengen werden in kontrollierten Batches verarbeitet, um Provider-Limits einzuhalten.
- Die vergebenen Scores spiegeln die Auffindbarkeit und Zitierfähigkeit in generativen KI-Suchmaschinen wider.
- Alle Modellausgaben werden vor dem Speichern strikt durch Pydantic-Schemas validiert, um Datenintegrität zu sichern.
