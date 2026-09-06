---
id: exclude-path-prefixes
version: 1
title: Pfad-Präfixe ausschließen
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - pfad-präfixe ausschließen
  - verzeichnis bei crawl überspringen
  - pfad blacklist url
  - news oder login bereiche ignorieren
keywords:
  - präfix ausschließen
  - pfad-blacklist
  - verzeichnis überspringen
  - crawler-filter
  - pfade ignorieren
  - crawl-umfang
suggested_prompts:
  - "Wie verhindere ich, dass der Crawler Bereiche wie /news oder /archiv durchsucht?"
  - "Kann ich Administrations- und Login-Pfade von der Analyse ausschließen?"
actions:
  - open_project_settings
related_articles:
  - include-path-prefixes
  - remove-url-from-project-scope
last_reviewed: 2026-09-05
---

## Short answer

Das Ausschließen von Pfad-Präfixen weist GEOlyse an, ganze Verzeichnisse wie dynamische News-Feeds, Kalender, interne Logins oder Archive beim Crawl zu überspringen.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und rufen Sie den Bereich **Crawl-Umfang** auf.
2. Suchen Sie das Textfeld **Pfad-Präfixe ausschließen**.
3. Geben Sie Pfadmuster ein, die ignoriert werden sollen, etwa `/news/`, `/events/` oder `/admin/`.
4. Tragen Sie jedes Präfix in eine eigene Zeile ein, um separate Regeln für die Verzeichnisstruktur zu definieren.
5. Prüfen Sie die Liste, damit keine wichtigen Inhaltsseiten versehentlich ausgeschlossen werden.
6. Klicken Sie auf **Änderungen speichern**, bevor Sie den nächsten Analyselauf starten.

## What happens next?

Trifft der Crawler auf Links mit einem dieser Präfixe, werden diese umgehend verworfen. Dadurch werden unnötige Downloads vermieden und Rechenkapazitäten für relevante Inhalte geschont.

## Important notes

- Ausschlussregeln besitzen stets strikten Vorrang vor der automatischen Linkerkennung und Sitemaps.
- Das Ausschließen von Pfaden löscht niemals das Projekt, frühere Läufe oder sonstige Projektdaten.
- Achten Sie darauf, dass wichtige Landingpages nicht unter ein versehentlich zu weit gefasstes Ausschluss-Präfix fallen.
