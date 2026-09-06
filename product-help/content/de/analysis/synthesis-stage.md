---
id: synthesis-stage
version: 1
title: "Stufe 5: Score-Aggregation und Empfehlungssynthese"
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Wie Scores synthetisiert werden
  - Empfehlungssynthese
  - Score-Aggregation
  - Letzte Pipelinestufe
keywords:
  - Synthese
  - Aggregation
  - Empfehlungen
  - GEO-Score
  - Content Gaps
  - Priorisierung
  - Abschlussphase
suggested_prompts:
  - "Was geschieht in der Synthesestufe?"
  - "Wie werden Gesamtergebnisse und Handlungsempfehlungen berechnet?"
actions:
  - open_geo_score
  - open_recommendations
  - open_history
related_articles:
  - llm-evaluation-stage
  - run-detail
  - analysis-stages
last_reviewed: 2026-09-05
---

## Short answer

Stufe 5 (Synthese) aggregiert die Einzelbewertungen aller Seiten und PDFs zu einem Gesamt-GEO-Score, identifiziert übergreifende Inhaltslücken und priorisiert Handlungsempfehlungen.

## Steps

1. Verfolgen Sie den aktiven Pipelinelauf in der Analysehistorie.
2. Beobachten Sie den Start von Stufe 5 (Synthese) unmittelbar nach Abschluss der LLM-Bewertungsstufe.
3. Überwachen Sie die Aggregationsschritte zur Berechnung gewichteter Kriterienwerte.
4. Warten Sie, bis das Status-Badge des Laufs von Running auf Completed wechselt.
5. Wechseln Sie in die Projektübersicht und den Empfehlungsbereich, um die Ergebnisse zu studieren.

## What happens next?

Die Synthese-Engine liest sämtliche in Stufe 4 erzeugten Bewertungsdatensätze aus. Sie berechnet gewichtete Projektwerte für alle sechs kanonischen Kriterien, ermittelt den Gesamt-GEO-Score und erfasst historische Vergleichsdifferenzen zum vorherigen Lauf. Parallel dazu fassen Synthese-Algorithmen redundante Befunde zusammen, identifizieren strategische Optimierungspotenziale und stufen Empfehlungen nach Dringlichkeit ein. Nach Abschluss schaltet die Pipeline den Status auf Completed und gibt die Projektsperre wieder frei.

## Important notes

- Die Synthesestufe arbeitet rein datenbankbasiert, setzt jedoch erfolgreich abgeschlossene Vorstufen voraus.
- Konnten keine Seiten bewertet werden, schließt die Synthese ohne Generierung von Scores ab.
- Generierte Aufgaben verweisen direkt auf die betroffenen URLs und Textstellen, um die Umsetzung zu erleichtern.
- Die synthetisierten Daten bilden die Grundlage für Berichte, Dashboards und Benchmark-Vergleiche.
