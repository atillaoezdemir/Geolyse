---
id: blocked-or-private-url
version: 1
title: Blockierte oder private URLs
locale: de
visibility: authenticated
contexts:
  - urls
  - troubleshooting
intents:
  - blockierte url fehlerbehebung
  - private intranet urls
  - firewall blockierte seiten
  - http 403 401 fehler crawl
keywords:
  - blockierte url
  - private url
  - intranet
  - firewall
  - http 403
  - http 401
suggested_prompts:
  - "Warum kann GEOlyse mein Intranet oder Staging-System nicht crawlen?"
  - "Wie verhält sich der Crawler bei passwortgeschützten Seiten?"
actions:
  - open_project_settings
related_articles:
  - robots-txt
  - unsupported-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse auditiert öffentlich zugängliche Webseiten; Bereiche hinter Login-Masken, HTTP-Authentifizierungen, CAPTCHAs oder Intranet-Firewalls können vom Crawler nicht erfasst werden.

## Steps

1. Kontrollieren Sie die Analyse-Logs in den **Laufdetails** auf Statuscodes wie HTTP 401 (Unauthorized) oder 403 (Forbidden).
2. Prüfen Sie, ob die Ziel-URL eine aktive Benutzersitzung, VPN oder SSO-Authentifizierung voraussetzt.
3. Stellen Sie bei Staging-Umgebungen sicher, dass öffentliche Anfragen oder die IP des Crawlers serverseitig freigeschaltet sind.
4. Entfernen Sie geschützte URLs aus dem Projektumfang oder richten Sie Pfadausschlüsse für `/admin` oder `/intranet` ein.
5. Speichern Sie die Einstellungen und starten Sie einen neuen Lauf auf öffentlichen Bereichen.

## What happens next?

Seiten, die aufgrund von Zugriffsbeschränkungen scheitern, werden mit Fehlerstatus protokolliert, ohne den restlichen Crawl abzubrechen oder andere Seiten zu blockieren.

## Important notes

- GEOlyse speichert keine Zugangsdaten und umgeht keine Authentifizierungs- oder Bezahlschranken.
- Nur Inhalte, die auch für generative KI-Suchmaschinen öffentlich lesbar sind, liefern aussagekräftige GEO-Scores.
- Blockierte URLs löschen zu keinem Zeitpunkt bestehende Projektdaten oder frühere Analyseergebnisse.
