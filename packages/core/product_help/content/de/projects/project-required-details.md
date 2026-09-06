---
id: project-required-details
version: 1
title: Erforderliche Projektdaten
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - erforderliche felder projekt
  - pflichtangaben projekt
  - welche daten für projekt nötig
  - projektangaben setup
keywords:
  - pflichtfelder
  - erforderliche angaben
  - projektname
  - start-url
  - kanonische domain
  - setup-anforderungen
suggested_prompts:
  - "Welche Pflichtfelder müssen beim Erstellen eines Projekts ausgefüllt werden?"
  - "Kann ich die erforderlichen Projektdaten später noch bearbeiten?"
actions:
  - open_create_project
  - open_project_settings
related_articles:
  - create-project
  - url-validation
last_reviewed: 2026-09-05
---

## Short answer

Jedes Projekt in GEOlyse erfordert bei der Erstellung genau zwei Pflichtfelder: einen eindeutigen Projektnamen und eine gültige, kanonische Start-URL. Alle weiteren Einstellungen sind optional.

## Steps

1. Rufen Sie die Maske zur Projekterstellung auf oder öffnen Sie die Projekteinstellungen eines bestehenden Projekts.
2. Tragen Sie in das Feld **Projektname** eine aussagekräftige Bezeichnung mit 3 bis 100 Zeichen ein.
3. Geben Sie in das Feld **Start-URL** die vollständige Domain-Adresse ein, beginnend mit http:// oder https://.
4. Stellen Sie sicher, dass die URL einen gültigen Hostnamen ohne Dateiendungen oder Abfrageparameter enthält.
5. Prüfen Sie optionale Einstellungen wie Crawl-Tiefe oder erlaubte Subdomains vor dem Speichern.
6. Klicken Sie auf **Projekt erstellen** oder **Speichern**, um die Eingaben zu bestätigen.

## What happens next?

Das System validiert die Eingaben und speichert den Projektdatensatz in der Datenbank. Anschließend können Sie die Projektübersicht öffnen oder den Crawl-Umfang weiter verfeinern.

## Important notes

- Der Projektname und die Start-URL bilden das Fundament für alle Berichte, Benchmark-Vergleiche und die Linkerkennung.
- Den Projektnamen können Sie jederzeit in den Einstellungen ändern, ohne bestehende Analyseergebnisse zu verfälschen.
- Eine Änderung der Start-URL verschiebt die Crawl-Grenze für künftige Durchläufe.
