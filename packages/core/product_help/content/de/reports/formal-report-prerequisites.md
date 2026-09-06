---
id: formal-report-prerequisites
version: 1
title: Voraussetzungen für formelle Berichte
locale: de
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - Voraussetzungen für Bericht
  - Warum kann ich keinen Bericht erstellen
  - Anforderungen Prüfbericht
  - abgeschlossenes Audit nötig
keywords:
  - Voraussetzungen
  - Pipeline-Lauf
  - Synthese
  - abgeschlossen
  - Anforderungen
  - Prüfbericht
suggested_prompts:
  - "Was benötige ich vor der Erstellung eines formellen Berichts?"
  - "Warum ist der Button zur Berichterstellung deaktiviert?"
actions:
  - open_reports
related_articles:
  - generate-formal-report
  - formal-report-overview
  - formal-report-failed
last_reviewed: 2026-09-05
---

## Short answer

Für die Erstellung eines formellen Berichts muss Ihr Projekt über mindestens einen erfolgreich abgeschlossenen Analyselauf verfügen. Der Pipeline-Lauf muss Crawling, Text- und PDF-Extraktion sowie die finale Score-Synthese vollständig und fehlerfrei durchlaufen haben.

## Steps

1. Öffnen Sie den Bereich Analyse-Historie innerhalb Ihres Projekts.
2. Prüfen Sie, ob mindestens ein Lauf mit dem grünen Status 'Abgeschlossen' verzeichnet ist.
3. Stellen Sie sicher, dass Seitenbefunde und GEO-Scores in der Projektübersicht berechnet wurden.
4. Wechseln Sie zum Reiter Berichte; der Button zur Berichterstellung ist nun aktiv.

## What happens next?

Sobald alle Voraussetzungen erfüllt sind, können Sie im Erstellungsdialog den gewünschten Quelllauf sowie die Zielsprache auswählen. Läuft derzeit noch eine Analyse, muss deren Abschluss abgewartet werden.

## Important notes

- Wartende, aktive, abgebrochene oder fehlgeschlagene Pipeline-Läufe können nicht als Datenquelle dienen.
- Projekte ohne gecrawlte Seiten oder ohne KI-Evaluierungsdaten können keinen narrativen Bericht erzeugen.
- Sind mehrere Läufe vorhanden, wählt GEOlyse standardmäßig den jüngsten Lauf, erlaubt jedoch auch ältere Läufe.
