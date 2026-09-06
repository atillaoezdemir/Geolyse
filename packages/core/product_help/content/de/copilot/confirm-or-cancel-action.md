---
id: confirm-or-cancel-action
version: 1
title: Bestätigen oder Abbrechen ausstehender Copilot-Aktionen
locale: de
visibility: authenticated
contexts:
  - project
  - copilot
intents:
  - copilot-aktion bestätigen
  - ausstehende aktion abbrechen
  - analysestart freigeben
  - aktionsvorschlag verwerfen
keywords:
  - bestätigen
  - abbrechen
  - aktionskarte
  - freigabe
  - ausführung
  - sicherheit
suggested_prompts:
  - "Wie bestätige oder verwerfe ich eine vom Copilot vorgeschlagene Aktion?"
  - "Was geschieht, wenn ich eine Aktionskarte abbreche?"
actions:
  - open_history
  - open_dashboard
related_articles:
  - pending-actions
  - navigation-actions
  - active-pipeline-run
last_reviewed: 2026-09-05
---

## Short answer
Der Zwei-Stufen-Bestätigungsdialog schützt Ihre Projekte vor unbeabsichtigten Änderungen. Sie müssen ausdrücklich auf Bestätigen klicken, um die Aktion auszuführen, oder auf Abbrechen, um sie zu verwerfen.

## Steps
1. Prüfen Sie die Aktionskarte in der Copilot-Seitenleiste aufmerksam.
2. Kontrollieren Sie die Zusammenfassung, den Zielprojektnamen und die vorgeschlagenen Werte.
3. Zur Freigabe klicken Sie auf Bestätigen; das System sperrt die Karte und sendet den Auftrag an den Server.
4. Zur Ablehnung klicken Sie auf Abbrechen; die Karte wird sofort als Abgebrochen markiert.
5. Lesen Sie die Rückmeldung des Copilot zur Bestätigung oder Stornierung.

## What happens next?
Wurde die Aktion bestätigt, führt die API den Befehl aus und die Karte zeigt den Abschlussstatus mitsamt Link an. Bei einem Abbruch werden keinerlei Daten verändert und der Freigabe-Token verfällt.

## Important notes
Einmal bestätigte und an das Backend übergebene Aufträge können nicht über die Chatkarte rückgängig gemacht werden. Ein gestarteter Pipeline-Lauf muss bei Bedarf im Analyse-Verlauf regulär abgebrochen werden.
