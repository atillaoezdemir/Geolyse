---
id: restore-excluded-url
version: 1
title: Ausgeschlossene URLs wiederherstellen
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - ausgeschlossene url wiederherstellen
  - url wieder einschließen
  - seite wieder für crawl freigeben
  - zuvor ausgeschlossene seite aufnehmen
keywords:
  - url wiederherstellen
  - url reaktivieren
  - wieder einschließen
  - crawl-umfang
  - scope-wiederherstellung
  - eingeschlossene liste
suggested_prompts:
  - "Wie stelle ich eine zuvor ausgeschlossene URL wieder für die Analyse her?"
  - "Wo sehe ich alle aktuell ausgeschlossenen URLs meines Projekts?"
actions:
  - open_project_settings
related_articles:
  - remove-url-from-project-scope
  - url-scope-overview
last_reviewed: 2026-09-05
---

## Short answer

Das Wiederherstellen einer ausgeschlossenen URL hebt deren Sperre auf, sodass die Seite bei zukünftigen Pipeline-Läufen wieder erfasst, gecrawlt und anhand der Kriterien bewertet wird.

## Steps

1. Öffnen Sie Ihr Projekt und wechseln Sie in den Reiter **Einstellungen**.
2. Rufen Sie die Konfiguration für den **Crawl-Umfang** auf.
3. Filtern Sie die Tabelle nach dem Status **Ausgeschlossen**, um alle derzeit gesperrten URLs einzusehen.
4. Suchen Sie die Webadresse oder das PDF-Dokument, das Sie reaktivieren möchten.
5. Klicken Sie neben dem Eintrag auf **Wiederherstellen** bzw. **Einschließen**.
6. Speichern Sie die Änderungen ab, um die Konfiguration für zukünftige Audits zu sichern.

## What happens next?

Die Adresse kehrt in den aktiven Adresspool zurück. Beim nächsten Analyselauf wird sie wieder regulär abgerufen, textuell erfasst und in das Kriterien-Scoring der Plattform einbezogen.

## Important notes

- Das Wiederherstellen startet keinen sofortigen Crawl; ein neuer Durchlauf muss manuell oder per Zeitplan gestartet werden.
- Gilt für die URL weiterhin ein allgemeiner Pfadausschluss oder ein robots.txt-Verbot, bleibt sie beim Crawl blockiert.
- Das Reaktivieren von URLs verändert oder löscht zu keinem Zeitpunkt bestehende Projektdaten oder Berichte.
