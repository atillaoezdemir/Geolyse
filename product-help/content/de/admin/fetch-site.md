---
id: fetch-site
version: 1
title: Ad-hoc-Abruf von URLs mit Site-Fetch
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - url-diagnose abrufen
  - einzelne seite test-crawlen
  - rohe html-extraktion prüfen
  - seitenantwort analysieren
keywords:
  - site-fetch
  - diagnose
  - statuscode
  - antwort-header
  - extrahiertes markdown
suggested_prompts:
  - "Wie rufe ich eine einzelne Webseite zur Prüfung ab?"
  - "Wo sehe ich das extrahierte Markdown einer bestimmten URL?"
actions:
  - open_site_fetch_admin
related_articles:
  - site-fetch-overview
  - website-blocks-crawler
  - robots-txt
last_reviewed: 2026-09-05
---

## Short answer
Der Ad-hoc-Abruf mit Site-Fetch überprüft unmittelbar, ob ein Zielserver den GEOlyse-Crawler-User-Agent akzeptiert, analysiert Statuscodes und erlaubt eine gründliche Begutachtung von extrahiertem Markdown und Server-Headern.

## Steps
1. Öffnen Sie die Administrationsoberfläche von Site-Fetch-Admin.
2. Fügen Sie die vollständige Zieladresse (inklusive vorangestelltem https://) in das Eingabefeld ein.
3. Wählen Sie aus, ob die Anfrage mit Standard-Browser-Headern oder der offiziellen GEOlyse-Crawler-Kennung erfolgen soll.
4. Klicken Sie auf den Button URL abrufen, um den Testverbindungsaufbau auszulösen.
5. Wechseln Sie flexibel zwischen den Reitern Extrahiertes Markdown, Rohes HTML, Antwort-Header und Metadaten, um alle Details zu analysieren.

## What happens next?
Der Diagnosedienst führt den Abruf durch, folgt eventuellen HTTP-Weiterleitungen bis zum festgelegten Limit, bereinigt HTML-Tags mit dem Standardextraktor und stellt den Text lesbar dar.

## Important notes
Erhält die Anfrage den Antwortcode HTTP 403 Forbidden oder 429 Too Many Requests, blockiert eine vorgeschaltete Web Application Firewall (WAF) oder ein Ratenbegrenzer den Zugriff. Prüfen Sie anhand der Server-Header, ob Schutzsysteme wie Cloudflare eine Freigabe erfordern.
