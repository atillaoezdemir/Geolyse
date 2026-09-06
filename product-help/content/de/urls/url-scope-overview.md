---
id: url-scope-overview
version: 1
title: Übersicht zum URL-Umfang
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - übersicht url-umfang
  - wie crawl scope funktioniert
  - projekt urls verwalten
  - url ein und ausschlussregeln
keywords:
  - url-umfang
  - crawl-scope
  - erkannte urls
  - eingeschlossene urls
  - ausgeschlossene urls
  - url-verwaltung
suggested_prompts:
  - "Wie funktioniert der URL-Umfang in GEOlyse?"
  - "Was ist der Unterschied zwischen erkannten, eingeschlossenen und ausgeschlossenen\
  \ URLs?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - add-url-to-project-scope
  - url-discovery
last_reviewed: 2026-09-05
---

## Short answer

Der URL-Umfang definiert die exakten Grenzen für Seiten und PDF-Dokumente, die von GEOlyse analysiert werden, aufgeteilt in erkannte, eingeschlossene und ausgeschlossene URLs.

## Steps

1. Öffnen Sie Ihr Projekt, wechseln Sie in die **Einstellungen** und wählen Sie **Crawl-Umfang**.
2. Prüfen Sie die Liste der **Erkannten URLs**, die über Sitemaps und interne Links gefunden wurden.
3. Kontrollieren Sie die **Eingeschlossenen URLs**, die gezielt für die Analyse hinterlegt sind.
4. Betrachten Sie die **Ausgeschlossenen URLs**, die während des Crawls ignoriert werden.
5. Passen Sie Pfadregeln oder Limits an, um den Prüfungsumfang vor dem nächsten Lauf zu schärfen.

## What happens next?

Beim nächsten Analyselauf gleicht der Discovery-Worker gefundene Links mit den Umfangsregeln ab und lädt ausschließlich freigegebene Seiten und Dokumente zur Text- und KI-Bewertung.

## Important notes

- Das Ausschließen von URLs löscht niemals das Projekt oder bereits vorhandene Prüfdaten.
- URLs außerhalb der erlaubten Hostnamen werden bei der Erkennung automatisch verworfen.
- Ein präziser URL-Umfang schont Ressourcen und konzentriert die Analyse auf strategisch relevante Inhalte.
