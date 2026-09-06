---
id: dismiss-task
version: 1
title: Nicht zutreffende Empfehlungen verwerfen
locale: de
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - empfehlung verwerfen
  - aufgabe ignorieren
  - empfehlung ausblenden
  - unpassenden vorschlag ablehnen
keywords:
  - verwerfen
  - ignorieren
  - ausblenden
  - unzutreffend
  - archiv
  - arbeitsliste bereinigen
suggested_prompts:
  - "Wann sollte ich eine Empfehlung verwerfen?"
  - "Wie entferne ich Empfehlungen, ohne sie umzusetzen?"
  - "Kann ich verworfene Empfehlungen später wiederherstellen?"
actions:
  - open_recommendations
related_articles:
  - recommendation-status
  - reopen-task
  - recommendations-overview
last_reviewed: 2026-09-05
---

## Short answer

Das Verwerfen einer Empfehlung ermöglicht es Ihnen, nicht zutreffende oder bewusst abgelehnte Vorschläge aus der aktiven Liste zu entfernen, während sie zur Nachvollziehbarkeit im Archiv erhalten bleiben.

## Steps

1. Öffnen Sie den Bereich **Empfehlungen** in Ihrem Projekt.
2. Steuern Sie die Empfehlung an, die Sie nicht umsetzen möchten.
3. Klicken Sie auf die Schaltfläche **Verwerfen** (Durchgestrichener Kreis) auf der Aufgabenkarte.
4. Lesen Sie den Hinweistext im Bestätigungsdialog, der erläutert, dass die Aufgabe jederzeit reaktiviert werden kann.
5. Bestätigen Sie den Vorgang mit einem Klick auf **Empfehlung verwerfen**.

## What happens next?

Die Aufgabe erhält den Status „Verworfen“, verschwindet aus der aktiven Übersicht und wird im Reiter **Erledigte Aufgaben** einsortiert.

## Important notes

- Das Verwerfen verhindert eine unübersichtliche Aufgabenliste, wenn KI-Vorschläge nicht zu den Vorgaben der Universität passen.
- Verworfene Aufgaben zählen nicht als gelöst für den GEO-Score; bestehende Defizite fließen weiterhin in die Kriterienbewertung ein.
- Sollte sich die redaktionelle Einschätzung ändern, lässt sich jeder verworfene Eintrag über die Reaktivieren-Schaltfläche zurückholen.
