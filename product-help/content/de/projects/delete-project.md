---
id: delete-project
version: 1
title: Projekt dauerhaft löschen
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - projekt löschen
  - projekt dauerhaft entfernen
  - website daten löschen
  - kaskadierendes löschen
keywords:
  - projekt löschen
  - dauerhafte löschung
  - kaskadierend
  - gefahrenzone
  - datenentfernung
  - unwiderruflich
suggested_prompts:
  - "Wie lösche ich ein Projekt und all seine Daten endgültig?"
  - "Was passiert mit der Crawl-Historie, wenn ein Projekt gelöscht wird?"
actions:
  - open_project_settings
  - open_projects
related_articles:
  - archive-project
  - project-status
last_reviewed: 2026-09-05
---

## Short answer

Das Löschen eines Projekts entfernt den Projektdatensatz mitsamt Crawl-Umfang, Seitenbefunden, PDF-Snapshots, Score-Historien und generierten Berichten unwiderruflich aus der Datenbank.

## Steps

1. Rufen Sie das zu löschende Projekt auf und öffnen Sie den Reiter **Einstellungen**.
2. Scrollen Sie nach unten zum Abschnitt **Gefahrenzone** am Ende der Einstellungsseite.
3. Klicken Sie auf die rote Schaltfläche **Projekt löschen**.
4. Lesen Sie die Sicherheitswarnung aufmerksam durch und tippen Sie den genauen Projektnamen zur Bestätigung ein.
5. Klicken Sie auf **Dauerhaft löschen**, um den Vorgang endgültig auszuführen.

## What happens next?

Das System führt eine kaskadierende Bereinigung aller verknüpften URLs, Textextrakte, KI-Bewertungen und Aufgaben aus der Datenbank durch. Sie werden danach automatisch zurück zur Projektübersicht geleitet.

## Important notes

- Die Löschung ist absolut endgültig und kann nicht rückgängig gemacht werden; nutzen Sie bei Zweifeln die Archivierung.
- Copilot besitzt strenge Sicherheitsgrenzen und wird Anweisungen zum Löschen von Projekten ausnahmslos verweigern.
- Das Löschen eines Benchmark-Clusters löscht niemals Projekte, doch das Löschen eines Projekts entfernt dieses aus allen zugeordneten Clustern.
