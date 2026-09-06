---
id: login-problem
version: 1
title: Fehlerbehebung bei der Administrator-Anmeldung und Zugangsdaten
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - anmeldung fehlgeschlagen
  - kann mich nicht einloggen
  - ungültige anmeldedaten
  - admin-passwort wiederherstellen
keywords:
  - login
  - anmeldedaten
  - passwort
  - admin-benutzer
  - authentifizierung
  - passwort zurücksetzen
suggested_prompts:
  - "Warum erhalte ich beim Anmelden die Meldung Ungültige Anmeldedaten?"
  - "Wie setze ich das Administratorpasswort in GEOlyse zurück?"
actions:
  - open_account
related_articles:
  - session-expired
  - permission-problem
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Anmeldefehler entstehen meist durch Tippfehler bei E-Mail-Adresse oder Passwort, versehentlich aktivierte Feststelltasten oder temporäre Verbindungsprobleme zwischen Authentifizierungsdienst und Plattformdatenbank.

## Steps
1. Geben Sie die hinterlegte Administrator-E-Mail-Adresse und das Passwort auf der Anmeldeseite sorgfältig erneut ein.
2. Kontrollieren Sie Ihre Computertastatur auf eine versehentlich aktivierte Feststelltaste (Caps Lock).
3. Deaktivieren Sie eventuelle Browser-Erweiterungen oder Passwort-Manager, die veraltete Anmeldedaten automatisch eintragen könnten.
4. Haben Sie das Administrator-Passwort vergessen, nutzen Sie auf dem Host-Server das administrative CLI-Skript (python create_admin.py), um ein neues Kennwort zu vergeben.
5. Rufen Sie die Anmeldemaske erneut auf und melden Sie sich mit den frisch vergebenen Zugangsdaten an.

## What happens next?
Nach erfolgreicher Prüfung der Anmeldedaten stellt der Server ein kryptografisch gesichertes JWT-Sitzungstoken aus und leitet Sie unmittelbar auf Ihr persönliches Arbeits-Dashboard weiter.

## Important notes
GEOlyse arbeitet mit einem strikten Single-Admin-Modell ohne öffentlichen E-Mail-Rücksetzdienst. Die Vergabe neuer Passwörter erfolgt aus Sicherheitsgründen stets über die geschützte Befehlszeile der Serverumgebung, um unberechtigte Zugriffe zuverlässig zu unterbinden.
