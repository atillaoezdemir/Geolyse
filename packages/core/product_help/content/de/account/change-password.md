---
id: change-password
version: 1
title: Administrator-Passwort ändern
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - administrator passwort aendern
  - kontopasswort sicher aktualisieren
  - passwortanforderungen in geolyse
  - zugangsdaten zuruecksetzen oder aendern
keywords:
  - passwort aendern
  - passwort aktualisieren
  - zugangsdaten
  - sicherheit
  - passwortrichtlinie
  - konto
suggested_prompts:
  - "Wie aendere ich mein Administrator-Passwort?"
  - "Welche Sicherheitsanforderungen gelten fuer das Passwort?"
actions:
  - open_account
related_articles:
  - account-security
  - signing-in
  - account-profile
last_reviewed: 2026-09-05
---

## Short answer

Administratoren können ihr Zugangskennwort im Kontobereich sicher aktualisieren, indem sie das aktuelle Kennwort bestätigen und ein neues starkes Passwort festlegen.

## Steps

1. Wechseln Sie über die Hauptseitenleiste in den Bereich Konto und wählen Sie den Reiter Sicherheit.
2. Geben Sie im Formular zur Passwortänderung Ihr bisheriges Kennwort in das Feld Aktuelles Passwort ein.
3. Tragen Sie Ihr gewünschtes neues Passwort unter Beachtung der Richtlinien in das Feld Neues Passwort ein.
4. Wiederholen Sie das neue Kennwort exakt im Bestätigungsfeld Neues Passwort bestätigen.
5. Klicken Sie auf Passwort aktualisieren, um das Kennwort kryptografisch gesichert in der Datenbank zu hinterlegen.

## What happens next?

Das neue Passwort wird nach modernen Hashing-Standards gespeichert, bestehende Sitzungen werden invalidiert und künftige Anmeldungen verlangen das neue Kennwort.

## Important notes

- Ein sicheres Kennwort muss mindestens 8 Zeichen umfassen und sollte Großbuchstaben, Kleinbuchstaben, Ziffern und Sonderzeichen kombinieren.
- Der Copilot ist aus Sicherheitsgründen strikt davon ausgeschlossen, Passwörter abzufragen, zu generieren oder zu verändern.
- Bei vollständigem Verlust des aktiven Kennworts ist ein manueller Reset über Server-Umgebungsvariablen oder die Datenbank nötig.
