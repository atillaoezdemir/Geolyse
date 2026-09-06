---
id: unsupported-url
version: 1
title: Nicht unterstützte URL-Typen
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - nicht unterstützte url-schemata
  - ungültige url-typen im crawl
  - warum wurde url übersprungen
  - behandlung nicht-web-protokolle
keywords:
  - nicht unterstützte url
  - protokoll-schemata
  - mailto
  - tel
  - javascript-links
  - übersprungene urls
suggested_prompts:
  - "Warum ignoriert GEOlyse mailto:- und tel:-Links?"
  - "Welche URL-Formate werden vom Crawler nicht unterstützt?"
actions:
  - open_create_project
  - open_project_settings
related_articles:
  - url-validation
  - blocked-or-private-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse analysiert öffentliche HTTP- und HTTPS-Webseiten sowie PDF-Dokumente; Protokolle wie mailto, Skripte oder nicht-textuelle Binärdateien werden beim Crawl übersprungen.

## Steps

1. Prüfen Sie die Discovery-Logs in den **Laufdetails** oder den URL-Umfang in den Einstellungen.
2. Identifizieren Sie nicht unterstützte Links wie `mailto:`, `tel:` oder `javascript:void(0)`.
3. Prüfen Sie, ob Medienformate wie Videostreams (`.mp4`), ZIP-Archive oder Installationsdateien verlinkt sind.
4. Stellen Sie sicher, dass wesentliche Inhalte als lesbarer HTML-Text oder barrierefreie PDF-Dokumente bereitstehen.
5. Entfernen oder korrigieren Sie fehlerhafte Linkformate auf Ihrem Webserver.
6. Starten Sie die Analyse nach Überprüfung der Linkstruktur erneut.

## What happens next?

Nicht unterstützte Protokolle und Mediendateien werden bei der Linknormalisierung verworfen und verbrauchen weder Seitenkontingente noch KI-Rechenzeit.

## Important notes

- Kontaktlinks wie `mailto:` werden dennoch als Textsignale für die Kriterien Authority und Citation erfasst, jedoch nicht als eigenständige Seite aufgerufen.
- Sprungmarken wie `#kontakt` werden auf die übergeordnete Basis-URL normalisiert.
- Das Vorhandensein nicht unterstützter URLs führt zu keinem Abbruch des Analyselaufs.
