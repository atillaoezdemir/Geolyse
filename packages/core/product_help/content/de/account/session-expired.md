---
id: session-expired
version: 1
title: Umgang mit abgelaufenen Sitzungen und Re-Authentifizierung
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - was tun wenn die sitzung ablaeuft
  - sitzungszeitueberschreitung waehrend der nutzung
  - reauthentifizierung nach inaktivitaet
  - token aktualisierung und anmeldeaufforderung
keywords:
  - sitzung abgelaufen
  - timeout
  - reauthentifizierung
  - token
  - inaktivitaet
  - sicherheitsabfrage
suggested_prompts:
  - "Warum ist meine GEOlyse-Sitzung abgelaufen?"
  - "Wie melde ich mich nach einem Timeout wieder sicher an?"
actions:
  - open_dashboard
related_articles:
  - signing-in
  - logout-and-session-revocation
  - account-security
last_reviewed: 2026-09-05
---

## Short answer

Administratorsitzungen laufen nach einer festgelegten Inaktivitätszeit automatisch ab, um privilegierte Verwaltungsfunktionen und Prüfdaten vor unbefugtem Zugriff zu schützen.

## Steps

1. Achten Sie auf den modalen Hinweis oder das Banner zur abgelaufenen Sitzung, das über den Ablauf des Authentifizierungs-Tokens informiert.
2. Geben Sie Ihr aktuelles Administrator-Kennwort in die angezeigte Re-Authentifizierungsmaske ein.
3. Klicken Sie auf Bestätigen oder Anmelden, um Ihr sicheres Sitzungstoken beim Authentifizierungsdienst zu erneuern.
4. Falls Sie zur Hauptanmeldeseite weitergeleitet werden, geben Sie Ihre regulären Zugangsdaten vollständig ein.
5. Nach erfolgreicher erneuter Anmeldung führt die Plattform Sie automatisch zu Ihrer vorherigen Arbeitsansicht zurück.

## What happens next?

Es wird ein neues Autorisierungstoken ausgestellt, das Ihre administrativen Rechte wiederherstellt und Live-Statusaktualisierungen im Dashboard reaktiviert.

## Important notes

- Bereits gestartete Pipeline-Analyseläufe und Crawling-Prozesse laufen auf dem Server unabhängig von Ihrer Browsersitzung fehlerfrei weiter.
- Automatische Timeouts schützen sensible administrative Systemeinstellungen, falls ein Arbeitsplatz ungesperrt bleibt.
- Stellen Sie sicher, dass Cookies und lokaler Speicher im Browser zugelassen sind, um Re-Authentifizierungen zuverlässig zu ermöglichen.
