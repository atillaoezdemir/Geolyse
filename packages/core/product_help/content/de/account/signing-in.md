---
id: signing-in
version: 1
title: Bei GEOlyse anmelden
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - bei geolyse anmelden
  - als administrator einloggen
  - probleme beim login beheben
  - anmeldedaten im portal eingeben
keywords:
  - anmelden
  - login
  - zugangsdaten
  - passwort
  - administrator
  - authentifizierung
suggested_prompts:
  - "Wie melde ich mich im Administrationsbereich an?"
  - "Was tue ich wenn meine Anmeldedaten abgelehnt werden?"
actions:
  - open_dashboard
  - open_account
related_articles:
  - session-expired
  - account-security
  - change-password
last_reviewed: 2026-09-05
---

## Short answer

Administratoren melden sich mit ihrem festgelegten Benutzernamen und dem zugehörigen sicheren Kennwort über die dedizierte Anmeldemaske bei GEOlyse an.

## Steps

1. Rufen Sie die Anmeldeseite auf, falls Sie über keine aktive authentifizierte Sitzung in Ihrem Browser verfügen.
2. Geben Sie Ihren registrierten administrativen Benutzernamen oder Ihre hinterlegte E-Mail-Adresse in das Eingabefeld ein.
3. Tragen Sie Ihr vertrauliches Administrator-Kennwort in das geschützte Passwortfeld ein.
4. Klicken Sie auf Anmelden, um Ihre Zugangsdaten an den internen Authentifizierungsdienst zu übermitteln.
5. Nach erfolgreicher Validierung der Zugangsdaten werden Sie unmittelbar auf das globale Dashboard weitergeleitet.

## What happens next?

Das System setzt ein kryptografisch geschütztes Sitzungscookie im Browser, das den vollständigen Zugriff auf Projektverwaltung, Pipeline-Starts und administrative Konfigurationen autorisiert.

## Important notes

- GEOlyse basiert auf einem geschlossenen Single-Admin-Modell ohne öffentliche Selbstregistrierung oder mehrstufige Team-Einladungen.
- Wiederholte fehlerhafte Anmeldeversuche aktivieren eine temporäre Ratendrosselung zum wirksamen Schutz vor Brute-Force-Angriffen.
- Sollte die Anmeldung fehlschlagen, überprüfen Sie die Feststelltaste Ihrer Tastatur oder kontaktieren Sie die Administration des Host-Servers.
