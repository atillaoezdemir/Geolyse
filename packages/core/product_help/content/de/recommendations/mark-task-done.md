---
id: mark-task-done
version: 1
title: Aufgaben als erledigt markieren
locale: de
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - aufgabe als erledigt markieren
  - empfehlung abschließen
  - status auf gelöst setzen
  - lösungsfortschritt erfassen
keywords:
  - erledigt markieren
  - abgeschlossen
  - lösungsquote
  - fortschritt
  - aufgaben archiv
  - bearbeitungsstand
suggested_prompts:
  - "Wie markiere ich eine Empfehlung als erledigt?"
  - "Wie verändert sich die Lösungsquote beim Erledigen?"
  - "Aktualisiert das Erledigen sofort meinen Punktestand?"
actions:
  - open_recommendations
related_articles:
  - recommendation-status
  - reopen-task
  - reanalyze-after-fix
last_reviewed: 2026-09-05
---

## Short answer

Das Markieren einer Empfehlung als erledigt dokumentiert, dass Sie die inhaltliche oder strukturelle Änderung im CMS publiziert haben, erhöht sofort Ihre Lösungsquote und verschiebt die Aufgabe ins Archiv.

## Steps

1. Öffnen Sie die Ansicht **Empfehlungen** in Ihrem Projekt.
2. Klappen Sie den betroffenen URL-Abschnitt auf und suchen Sie die gewünschte Aufgabe.
3. Stellen Sie sicher, dass die geforderten Daten (z. B. Fristen, Schema-Daten oder Modultexte) auf der Live-Webseite veröffentlicht sind.
4. Klicken Sie auf die Schaltfläche **Als erledigt markieren** (Häkchen-Symbol) auf der rechten Seite der Empfehlungskarte.
5. Verfolgen Sie den sofortigen Anstieg der prozentualen **Lösungsquote** in der oberen Kennzahlenleiste.

## What happens next?

Die Empfehlung wechselt von „Offen“ zu „Erledigt“ und wird in den Reiter **Erledigte Aufgaben** verschoben. Eine Erfolgsmeldung bestätigt die Aktion.

## Important notes

- Das Markieren als erledigt ist ein Workflow-Schritt im Interface und startet nicht automatisch einen Web-Crawl.
- Um den Erfolg technisch zu verifizieren und den GEO-Score anzuheben, starten Sie eine Seitenanalyse oder einen Gesamtlauf.
- Stellt eine Folgeanalyse fest, dass das Problem weiterhin besteht, wird die Aufgabe erneut zur Prüfung vorgelegt.
