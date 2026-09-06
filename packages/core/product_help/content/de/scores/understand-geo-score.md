---
id: understand-geo-score
version: 1
title: Berechnung des GEO-Scores verstehen
locale: de
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - wie wird der geo score berechnet
  - berechnung des geo scores verstehen
  - faktoren für geo score
  - zusammensetzung gesamtwert
keywords:
  - berechnung
  - kanonische kriterien
  - llm evaluation
  - synthese
  - gewichtung
  - aggregation
suggested_prompts:
  - "Wie berechnet GEOlyse den 0-100 Gesamtwert?"
  - "Welche Faktoren fließen in den GEO-Score ein?"
  - "Wie beeinflussen Einzelseiten den Projekt-Score?"
actions:
  - open_geo_score
  - open_project_overview
related_articles:
  - geo-score-overview
  - score-criteria
  - score-change
last_reviewed: 2026-09-05
---

## Short answer

Der GEO-Score wird berechnet, indem alle gecrawlten Webseiten und PDF-Assets anhand der sechs kanonischen Kriterien – Coverage, Evidence, Coherence, Clarity, Authority und Citation – evaluiert und durch mehrstufige LLM-Prüfungen zu einem normalisierten Gesamtwert von 0 bis 100 aggregiert werden.

## Steps

1. Öffnen Sie Ihr Projekt-Dashboard und navigieren Sie zum Reiter **GEO-Score**.
2. Prüfen Sie die **Kriterien-Beitragsmatrix**, um die Punktwerte der sechs Bewertungsdimensionen einzusehen.
3. Klicken Sie auf einzelne Kriterienkarten, um detaillierte Seitenbewertungen und LLM-Begründungen zu untersuchen.
4. Vergleichen Sie die Punkteverteilung zwischen HTML-Webseiten und verlinkten PDF-Dokumenten.
5. Lesen Sie die Synthese-Zusammenfassung, um die Zusammenführung von Einzelbewertungen in das Gesamtergebnis nachzuvollziehen.

## What happens next?

Das genaue Verständnis der Kriterienzusammensetzung erlaubt es Ihnen, gezielt die am schlechtesten bewerteten Säulen anzugehen, wodurch sich Auffindbarkeit und Zitationshäufigkeit rasch steigern lassen.

## Important notes

- Die Berechnung stützt sich auf deterministische Aggregationsalgorithmen, die auf die Evaluationsergebnisse aus Stufe 4 (LLM-Bewertung) angewendet werden.
- Wichtige Einstiegs- und Studiengangsseiten fließen mit höherer Relevanz in die gewichtete Gesamtwertung ein.
- Der Gesamtwert aktualisiert sich ausschließlich bei erfolgreichem Abschluss von Stufe 5 (Synthesestufe) einer Analysepipeline.
