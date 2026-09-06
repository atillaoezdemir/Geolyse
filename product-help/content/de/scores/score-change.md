---
id: score-change
version: 1
title: Veränderungen des GEO-Scores verstehen
locale: de
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - warum ändert sich der geo score
  - score nach analyse gesunken
  - ursachen für punkteveränderung
  - analyse durchläufe vergleichen
keywords:
  - score änderung
  - punkteabfall
  - punktezunahme
  - crawl erweiterung
  - inhaltsänderungen
  - vergleich
suggested_prompts:
  - "Warum hat sich mein GEO-Score nach dem letzten Durchlauf verändert?"
  - "Was führte zum plötzlichen Absinken meines Werts?"
  - "Wie wirken sich neu gecrawlte URLs auf den Score aus?"
actions:
  - open_geo_score
  - open_history
related_articles:
  - score-history
  - score-update-timing
  - reanalyze-after-fix
last_reviewed: 2026-09-05
---

## Short answer

Veränderungen des GEO-Scores zwischen zwei Analyseläufen spiegeln vorgenommene Inhaltsüberarbeitungen wider, resultieren aus einer Ausweitung des Crawl-Umfangs (z. B. Erfassung minderwertiger Unterseiten) oder zeigen die erfolgreiche Umsetzung von Empfehlungen.

## Steps

1. Öffnen Sie Ihr Projekt-Dashboard und navigieren Sie zum Reiter **GEO-Score**.
2. Klicken Sie auf die Karte **Score-Verlauf**, um die Differenz zwischen dem aktuellen und früheren Durchläufen einzusehen.
3. Wechseln Sie in den Bereich **Verlauf**, um die Anzahl erfasster Webseiten und PDFs zwischen den Durchläufen zu vergleichen.
4. Prüfen Sie, ob neue URL-Pfade unfertige Seiten, Vorlagen oder unformatierte PDF-Dateien in den Analysebereich eingebracht haben.
5. Kontrollieren Sie im Aufgabenbereich, ob gelöste Aufgaben verifiziert oder mangels Nachweisen wiedereröffnet wurden.

## What happens next?

Die Analyse der Punktdifferenzen hilft Ihnen zu überprüfen, ob redaktionelle Maßnahmen die gewünschte Wirkung zeigten oder ob neu erfasste Seiten den Gesamtschnitt senken.

## Important notes

- Eine Erhöhung der Crawl-Grenzen kann den Gesamtwert temporär drücken, wenn dabei inhaltsarme Nebenbereiche erfasst werden.
- Werden Fristen, Zahlen oder Dozentennamen gelöscht, führt dies zu einem direkten Abfall der Evidence- und Authority-Werte.
- Nicht abgeschlossene oder abgebrochene Analyseläufe verändern den gespeicherten Punktestand nicht.
