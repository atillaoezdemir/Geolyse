---
id: empty-analysis-results
version: 1
title: Fehlerbehebung bei noch nicht berechneten Projektbewertungen
locale: de
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - noch keine ergebnisse
  - noten werden nicht angezeigt
  - leeres projekt-dashboard
  - fehlender geo-score
keywords:
  - leerer zustand
  - keine ergebnisse
  - fehlende noten
  - erster lauf
  - dashboard
  - initialer audit
suggested_prompts:
  - "Warum zeigen alle Scorecards meines Projekts nur Striche?"
  - "Wie erzeuge ich erste Ergebnisse für ein neu angelegtes Projekt?"
actions:
  - open_history
  - open_dashboard
related_articles:
  - analysis-failed
  - slow-analysis
  - report-not-ready
last_reviewed: 2026-09-05
---

## Short answer
Nach dem Erstellen eines neuen Projekts zeigen alle Scorecards, Kriteriendiagramme und Aufgabenlisten leere Platzhalter („--“), bis der allererste Pipeline-Analyselauf erfolgreich abgeschlossen ist.

## Steps
1. Öffnen Sie die Projektübersicht und prüfen Sie die Scorecard-Karten auf Platzhalterstriche.
2. Vergewissern Sie sich anhand des Statusabzeichens, dass das Projekt Aktiv und nicht Inaktiv geschaltet ist.
3. Klicken Sie auf die Schaltfläche Analyse starten in der Übersicht oder wechseln Sie zum Analyse-Verlauf.
4. Prüfen Sie die hinterlegten Crawl-Grenzen wie erlaubte Pfade und maximale Seitenzahlen.
5. Starten Sie den Audit und verfolgen Sie die Fortschrittsanzeige durch alle fünf Stufen.
6. Aktualisieren Sie die Ansicht, sobald der Lauf den Status Abgeschlossen erreicht hat.

## What happens next?
Nach erfolgreichem Abschluss der Synthesestufe werden die Gesamtnoten berechnet und persistiert. Alle Übersichtskarten, Kriterienanalysen, Seitenbefunde und Berichtsfunktionen füllen sich sofort mit echten Daten.

## Important notes
Wurde bereits ein Audit gestartet und die Karten bleiben dennoch leer, prüfen Sie im Analyse-Verlauf, ob der Lauf vor Stufe 5 abgebrochen wurde oder fehlschlug. Nur vollständig abgeschlossene Läufe liefern berechnete Scores.
