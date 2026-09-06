---
id: report-not-ready
version: 1
title: Beheben von blockierten formalen Berichtserstellungen
locale: de
visibility: authenticated
contexts:
  - project
  - reports
intents:
  - formaler bericht button deaktiviert
  - bericht nicht bereit
  - bericht kann nicht erstellt werden
  - voraussetzungen formaler bericht
keywords:
  - formaler bericht
  - deaktiviert
  - nicht bereit
  - voraussetzungen
  - audit erforderlich
  - synthese
suggested_prompts:
  - "Warum ist die Schaltfläche Formalen Bericht erstellen deaktiviert?"
  - "Welche Voraussetzungen müssen vor der Berichtserstellung erfüllt sein?"
actions:
  - open_reports
  - open_history
related_articles:
  - no-results-yet
  - analysis-failed
  - benchmark-not-loading
last_reviewed: 2026-09-05
---

## Short answer
Die Schaltfläche Formalen Bericht erstellen bleibt deaktiviert, solange für das Projekt kein erfolgreich abgeschlossener Analyselauf mitsamt Synthese vorliegt. Berichte setzen berechnete Scores voraus.

## Steps
1. Öffnen Sie den Bereich Berichte über das linke Projektmenü.
2. Bewegen Sie den Mauszeiger über die ausgegraute Schaltfläche, um den Hinweis-Tooltip zu lesen.
3. Wechseln Sie zum Analyse-Verlauf und überprüfen Sie, ob ein Lauf mit dem Status Abgeschlossen existiert.
4. Liegt noch kein erfolgreicher Lauf vor, klicken Sie auf Analyse starten, um die Pipeline auszuführen.
5. Warten Sie den Abschluss der Synthesephase ab und prüfen Sie das Vorhandensein des GEO-Gesamtwerts.
6. Kehren Sie zu Berichte zurück; der Button ist nun aktiv und farbig hervorgehoben.

## What happens next?
Ein Klick auf den aktiven Button öffnet den Konfigurationsdialog, in dem Sie die Berichtssprache (Deutsch oder Englisch) und optionale Anmerkungen festlegen, bevor das druckfertige PDF erzeugt wird.

## Important notes
Formale Berichte dienen als offizielle Präsentationsdokumente für Hochschulleitungen. Sie erfordern verifizierte Bewertungen aller sechs kanonischen Kriterien; unvollständige Teilläufe können nicht exportiert werden.
