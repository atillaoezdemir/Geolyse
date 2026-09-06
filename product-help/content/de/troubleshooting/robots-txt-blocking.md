---
id: robots-txt-blocking
version: 1
title: Diagnose von Ausschlüssen durch robots.txt
locale: de
visibility: authenticated
contexts:
  - project
  - urls
intents:
  - robots.txt ausschluss
  - crawler beachtet robots.txt
  - fehlende seiten robots.txt
  - crawl-ausschluss diagnostizieren
keywords:
  - robots.txt
  - disallow
  - ausschlüsse
  - crawler-regeln
  - user-agent
  - discovery
suggested_prompts:
  - "Warum werden bestimmte Abschnitte meiner Website nicht gecrawlt?"
  - "Wie interpretiert GEOlyse die Vorgaben in robots.txt?"
actions:
  - open_site_fetch_admin
  - open_history
related_articles:
  - website-blocks-crawler
  - fetch-site
  - analysis-failed
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse beachtet das Robots-Exclusion-Protokoll strikt. Fehlen bestimmte Verzeichnisse in den gecrawlten Seiten, enthält die Datei robots.txt der Zielseite sehr wahrscheinlich Disallow-Anweisungen für diese Pfade.

## Steps
1. Hängen Sie im Browser /robots.txt an Ihre Domain an (z. B. https://hochschule.de/robots.txt).
2. Alternativ können Sie die Datei direkt über Site-Fetch-Admin aufrufen und analysieren.
3. Suchen Sie nach Abschnitten für User-agent: * oder spezifische Crawler-Einträge.
4. Prüfen Sie, ob relevante Pfade (wie /studiengaenge oder /downloads) mit einer Disallow-Regel versehen sind.
5. Verwalten Sie die Website selbst, passen Sie die robots.txt an, um das Auslesen gewünschter Bildungsangebote zu gestatten.
6. Starten Sie nach dem Veröffentlichen der geänderten Datei einen neuen Analyselauf.

## What happens next?
In Stufe 1 (Discovery) lädt der Crawler die neuen robots.txt-Regeln, hebt vorherige Pfadsperren auf und nimmt die freigegebenen Adressen sofort in den Crawl-Umfang auf.

## Important notes
GEOlyse umgeht keine Disallow-Vorgaben, da auch moderne KI-Suchmaschinen wie Perplexity oder ChatGPT diese Sperren respektieren. Für Inhalte mit Disallow-Vermerk kann folglich keine KI-Sichtbarkeit erzielt werden.
