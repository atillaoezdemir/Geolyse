---
id: session-timeout
version: 1
title: Umgang mit abgelaufenen Sitzungen und Re-Authentifizierung
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - sitzung abgelaufen
  - http 401 unautorisiert
  - automatisch abgemeldet
  - sitzung erneut anmelden
keywords:
  - sitzung
  - token
  - jwt
  - abgelaufen
  - timeout
  - unautorisiert
suggested_prompts:
  - "Warum wurde ich unerwartet auf die Anmeldeseite weitergeleitet?"
  - "Wie stelle ich meine Sitzung nach einem Timeout wieder her?"
actions:
  - open_account
related_articles:
  - login-problem
  - permission-problem
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Benutzersitzungen laufen nach längerer Inaktivität oder nach Erreichen der konfigurierten Token-Lebensdauer automatisch ab. Nachfolgende API-Anfragen melden daraufhin den Autorisierungsfehler HTTP 401 Unauthorized.

## Steps
1. Erscheint die Benachrichtigung Sitzung abgelaufen oder werden Sie automatisch zur Anmeldeseite geleitet, bewahren Sie Ruhe.
2. Tragen Sie Ihre bekannten Administrator-Zugangsdaten in das Anmeldeformular ein.
3. Klicken Sie auf Anmelden, um eine neue, sichere Sitzung zu eröffnen.
4. Nach erfolgreicher Authentifizierung führt das System Sie automatisch auf Ihre zuvor geöffnete Arbeitsansicht zurück.
5. Verfällt Ihre Sitzung ungewöhnlich schnell, kontrollieren Sie bitte die Uhrzeitsynchronisation Ihres Betriebssystems.

## What happens next?
Der Server generiert ein neues, kryptografisch signiertes JWT-Token. Dadurch werden alle administrativen Rechte wiederhergestellt und Live-Verbindungen zu Copilot sowie Pipeline-Monitoren reaktiviert.

## Important notes
Die automatische Sitzungsbegrenzung schützt administrative Audit-Werkzeuge wirksam vor unbefugtem Zugriff bei unbeaufsichtigten Endgeräten. Laufende Analysen und Hintergrund-Worker auf dem Server werden durch den Sitzungsablauf im Browser nicht beeinträchtigt und setzen ihre Aufgaben fort. Bereits geladene Ergebnisse bleiben vollständig in der Datenbank erhalten.
