---
id: logout-and-session-revocation
version: 1
title: Abmelden und Sitzungswiderruf
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - sich sicher von geolyse abmelden
  - aktive authentifizierungssitzung widerrufen
  - auth cookies und token loeschen
  - administratorzugriff sicher beenden
keywords:
  - abmelden
  - logout
  - sitzungswiderruf
  - cookies loeschen
  - sitzung beenden
  - sicherheit
suggested_prompts:
  - "Wie melde ich mich sicher von GEOlyse ab?"
  - "Werden beim Abmelden alle Authentifizierungs-Cookies widerrufen?"
actions:
  - open_account
related_articles:
  - signing-in
  - session-expired
  - account-security
last_reviewed: 2026-09-05
---

## Short answer

Das Abmelden von GEOlyse widerruft die aktive Administratorsitzung auf dem Server und entfernt alle Authentifizierungs-Cookies und gecachten Tokens aus dem Browser.

## Steps

1. Klicken Sie auf Ihr Administrator-Profilsymbol oder öffnen Sie den Menüpunkt Konto in der Hauptnavigation.
2. Wählen Sie die Schaltfläche Abmelden im Kontoverwaltungsbereich aus.
3. Bestätigen Sie den Vorgang, falls ein Bestätigungsdialog im Browserfenster eingeblendet wird.
4. Das Frontend sendet eine strukturierte Widerrufsanfrage an den Authentifizierungsendpunkt des Servers.
5. Überprüfen Sie die unmittelbare Weiterleitung auf die standardmäßige Anmeldeseite der Plattform.

## What happens next?

Der Server entwertet das aktive Token und der Browser löscht das Authentifizierungscookie, sodass jeder künftige Zugriff eine erneute Anmeldung erfordert.

## Important notes

- Laufende Hintergrund-Pipelines, Web-Crawls und terminierte Berichterstellungen setzen ihre Arbeit auf dem Server unbeeinflusst fort.
- Führen Sie immer eine explizite Abmeldung durch, wenn Sie an geteilten, geliehenen oder öffentlich zugänglichen Computern arbeiten.
- Das bloße Schließen von Tabs beendet die Sitzung je nach Wiederherstellungsoptionen des Browsers unter Umständen nicht sofort.
