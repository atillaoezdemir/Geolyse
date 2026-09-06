---
id: account-security
version: 1
title: Kontosicherheit und Sitzungsisolierung
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - wie geolyse administratorzugangsdaten schuetzt
  - best practices fuer kontosicherheit
  - sitzungsisolierung und sichere cookie verwaltung
  - unbefugten plattformzugriff verhindern
keywords:
  - sicherheit
  - sitzungsisolierung
  - httponly cookies
  - zugangsschutz
  - haertung
  - datensicherheit
suggested_prompts:
  - "Wie schuetzt GEOlyse das Administratorkonto?"
  - "Welche Schutzmechanismen greifen bei der Sitzungsverwaltung?"
actions:
  - open_account
related_articles:
  - change-password
  - logout-and-session-revocation
  - admin-access
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse schützt das Administratorkonto durch kryptografisches Passwort-Hashing, strikte Sitzungsisolierung und gehärtete Cookie-Sicherheitsrichtlinien.

## Steps

1. Cookie-Sicherheitsattribute prüfen: Sitzungstoken werden als HttpOnly, SameSite=Lax und Secure übertragen, wodurch clientseitige XSS-Angriffe abgewehrt werden.
2. Verschlüsselten Transport sicherstellen: Gewährleisten Sie, dass der Zugriff auf Benutzeroberfläche und REST-APIs ausnahmslos über TLS (HTTPS) erfolgt.
3. Passworthygienen einhalten: Aktualisieren Sie das administrative Kennwort regelmäßig und verwenden Sie keine Passwörter aus anderen Systemen.
4. Sitzungen an fremden Geräten beenden: Nutzen Sie die explizite Abmeldefunktion konsequent beim Verlassen ungesicherter oder geteilter Rechner.
5. Serverkonfigurationen absichern: Schützen Sie Server-Umgebungsdateien (.env) mit Datenbankzugangsdaten und KI-API-Schlüsseln vor unbefugtem Lesezugriff.

## What happens next?

Integrierte Sicherheits-Middleware prüft eingehende Tokensignaturen kontinuierlich und beendet inaktive Sitzungen nach Ablauf definierter Fristen automatisch.

## Important notes

- Der Copilot arbeitet streng isoliert und kann weder Servergeheimnisse noch Sitzungstoken oder Benutzerpasswörter einsehen.
- Das fokussierte Single-Admin-Modell schließt Berechtigungseskalationen und Datenabflüsse zwischen Mandanten strukturell vollständig aus.
- Alle sicherheitsrelevanten Anmelde- und Sitzungsereignisse werden zur Einhaltung von Compliance-Vorgaben in Systemprotokollen erfasst.
