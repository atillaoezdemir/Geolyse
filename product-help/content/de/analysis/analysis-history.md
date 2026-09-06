---
id: analysis-history
version: 1
title: Analysehistorie und Audit-Protokolle einsehen
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Analysehistorie einsehen
  - Audit-Protokoll früherer Läufe
  - Vergangene Pipelineläufe anzeigen
  - Historische Analysedaten
keywords:
  - Historie
  - Analysehistorie
  - Frühere Läufe
  - Audit-Protokolle
  - Laufprotokolle
  - Zeitstempel
  - Verlauf
suggested_prompts:
  - "Wo kann ich die Historie vergangener Analysen einsehen?"
  - "Wie vergleiche ich Ergebnisse früherer Audits?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - run-detail
  - pipeline-run-id
  - start-analysis
last_reviewed: 2026-09-05
---

## Short answer

Die Analysehistorie bietet ein lückenloses chronologisches Protokoll aller durchgeführten Pipelineläufe Ihres Projekts mit Statusangaben, Laufzeiten und Telemetriedaten.

## Steps

1. Wählen Sie Ihr Projekt aus der Projektliste in der Hauptnavigation aus.
2. Klicken Sie in der horizontalen Projekt-Navigation auf den Reiter Analysehistorie.
3. Durchsuchen Sie die chronologische Tabelle aller bisherigen Analyseausführungen.
4. Nutzen Sie bei Bedarf Filter nach Ausführungsstatus wie Completed, Failed oder Cancelled.
5. Klicken Sie auf eine Zeile in der Tabelle, um die detaillierte Laufansicht zu öffnen.

## What happens next?

Die Ansicht ruft alle gespeicherten Ausführungsdatensätze zur Projekt-ID aus der Datenbank ab. Jeder Eintrag zeigt Startzeitpunkt, eindeutige Pipeline-Run-UUID, Status-Badge, Gesamtlaufzeit sowie die Anzahl verarbeiteter Seiten und Dokumente. Ein Klick auf einen Eintrag führt in die Detailansicht, in der Sie einzelne Stufenzeiten, Worker-Logs und Fehlermeldungen analysieren können. Da historische Läufe unveränderlich gespeichert werden, bleibt die Entwicklung Ihrer Website-Qualität dauerhaft nachvollziehbar.

## Important notes

- Audit-Einträge bleiben dauerhaft erhalten und dienen als verlässliche Basis für Trend- und Benchmark-Analysen.
- Ein aktuell aktiver Lauf wird ganz oben in der Liste mit einer dynamischen Fortschrittsanzeige hervorgehoben.
- Über die Steuerelemente der Historie können Sie neue Analysen anstoßen oder fehlgeschlagene Läufe wiederholen.
- Die angezeigte Run-UUID erleichtert die eindeutige Zuordnung bei Rückfragen oder Diagnosen im Systemprotokoll.
