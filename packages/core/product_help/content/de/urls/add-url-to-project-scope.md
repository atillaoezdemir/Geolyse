---
id: add-url-to-project-scope
version: 1
title: URLs zum Projektumfang hinzufügen
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - url zu scope hinzufügen
  - manuelle url aufnahme
  - bestimmte seite crawlen
  - neue url für audit einschließen
keywords:
  - url hinzufügen
  - manuelle aufnahme
  - crawl-umfang
  - zielseite
  - prioritäre url
  - scope-konfiguration
suggested_prompts:
  - "Wie kann ich manuell eine bestimmte URL zur Analyse hinzufügen?"
  - "Kann ich Seiten analysieren, die nicht in der Sitemap verlinkt sind?"
actions:
  - open_project_settings
related_articles:
  - url-scope-overview
  - remove-url-from-project-scope
last_reviewed: 2026-09-05
---

## Short answer

In den Projekteinstellungen können Sie gezielt Webseiten oder PDF-URLs manuell hinzufügen, damit wichtige Zielseiten oder verwaiste Dokumente zuverlässig erfasst werden.

## Steps

1. Öffnen Sie das gewünschte Projekt und wechseln Sie in den Reiter **Einstellungen**.
2. Wählen Sie den Bereich **Crawl-Umfang**.
3. Suchen Sie die Tabelle für **Manuelle URLs** bzw. **Eingeschlossene URLs**.
4. Klicken Sie auf die Schaltfläche **URL hinzufügen**.
5. Geben Sie die vollständige URL beginnend mit http:// oder https:// ein, passend zu den erlaubten Hosts.
6. Klicken Sie auf **Speichern**, um die Aufnahme zu bestätigen.

## What happens next?

Die URL wird als fester Bestandteil des Prüfumfangs gespeichert. Beim nächsten Durchlauf wird sie priorisiert abgerufen, analysiert und in die Kriterienbewertung einbezogen.

## Important notes

- Manuell hinzugefügte Adressen müssen zu den für das Projekt freigegebenen Hostnamen gehören.
- Das Hinzufügen einer URL überschreibt oder löscht zu keinem Zeitpunkt bestehende Projektdaten.
- Wird die hinzugefügte Seite durch die robots.txt blockiert, kann der Crawler ihren Inhalt nicht erfassen.
