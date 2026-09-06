---
id: url-validation
version: 1
title: Validierungsregeln für Start-URLs
locale: de
visibility: authenticated
contexts:
  - projects
  - urls
intents:
  - url validierungsregeln
  - warum ist start url ungültig
  - format start url geolyse
  - domain validierung
keywords:
  - url validierung
  - kanonische url
  - protokoll
  - hostname format
  - syntaxprüfung
  - http https
suggested_prompts:
  - "Warum wird meine Start-URL als ungültig abgelehnt?"
  - "Welches URL-Format verlangt GEOlyse bei der Projekteinrichtung?"
actions:
  - open_create_project
  - open_project_settings
related_articles:
  - project-required-details
  - unsupported-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse prüft Start-URLs streng, um sicherzustellen, dass standardkonforme HTTP- oder HTTPS-Protokolle verwendet werden, ein gültiger Hostname vorliegt und fehlerhafte Parameter vermieden werden.

## Steps

1. Prüfen Sie, ob die URL mit einem gültigen Schema beginnt: `https://` oder `http://`.
2. Vergewissern Sie sich, dass die Adresse einen auflösbaren Hostnamen mit anerkannter Top-Level-Domain enthält.
3. Entfernen Sie Dateipfade wie `/index.html`, Abfrageparameter wie `?session=123` und Fragment-Hashes wie `#main`.
4. Stellen Sie sicher, dass keine Sonderzeichen oder unvollständigen Leerzeichen enthalten sind.
5. Fügen Sie die bereinigte URL in das Eingabefeld ein und achten Sie auf die Bestätigungsanzeige.

## What happens next?

Nach erfolgreicher Validierung schaltet das Formular die Schaltfläche zum Speichern frei. Der Crawler nutzt diese Start-URL als Haupt-Seed für Sitemaps und die interne Linkextraktion.

## Important notes

- Protokolle wie `ftp://`, `mailto:`, `tel:` oder Skripte werden vom Validator grundsätzlich abgewiesen.
- Lokale Adressen wie `localhost` oder interne IP-Adressen können von den Pipeline-Workern nicht erreicht werden.
- Verwendet Ihre Website eine automatische Weiterleitung auf HTTPS, tragen Sie direkt die sichere `https://`-Adresse ein.
