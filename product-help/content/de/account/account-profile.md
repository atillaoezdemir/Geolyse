---
id: account-profile
version: 1
title: Administratorprofil und Kontaktdaten verwalten
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - administratorprofil einsehen und aktualisieren
  - kontakt e-mail-adresse des admins aendern
  - profileinstellungen verwalten
  - wo finde ich profilinformationen des administrators
keywords:
  - profil
  - admin profil
  - kontakt email
  - benutzername
  - kontoeinstellungen
  - administrator
suggested_prompts:
  - "Wo kann ich meine Profileinstellungen einsehen?"
  - "Wie aktualisiere ich meine hinterlegte E-Mail-Adresse?"
actions:
  - open_account
related_articles:
  - change-password
  - admin-access
  - account-security
last_reviewed: 2026-09-05
---

## Short answer

Der Bereich Kontoprofil ermöglicht Administratoren die Einsicht und Pflege ihrer Identitätsdaten, des Benutzernamens sowie der primären Benachrichtigungsadresse.

## Steps

1. Öffnen Sie den Bereich Konto über das Benutzersymbol oder den Menüpunkt in der primären Seitenleiste.
2. Finden Sie den Abschnitt Profildetails mit der Übersicht über den aktiven Benutzernamen und die hinterlegte E-Mail-Adresse.
3. Passen Sie Ihre Kontakt-E-Mail-Adresse oder den angezeigten Namen in den entsprechenden Textfeldern an.
4. Klicken Sie auf Änderungen speichern, um die aktualisierten Daten dauerhaft in der Systemdatenbank zu sichern.
5. Prüfen Sie die Bestätigungsmeldung, die den erfolgreichen Abschluss der Profilaktualisierung anzeigt.

## What happens next?

Die aktualisierten Angaben werden unmittelbar für alle Systembenachrichtigungen, Audit-Protokolle und als Urheberangaben in formalen Prüfberichten wirksam.

## Important notes

- Im Single-Admin-Modell von GEOlyse repräsentiert dieses Profil den alleinigen Systemadministrator der gesamten Plattform.
- Die Änderung der Kontaktadresse betrifft Benachrichtigungen, ändert jedoch weder Ihren Benutzernamen noch das bestehende Kennwort.
- Der Copilot darf und kann aus Sicherheitsgründen keinerlei Profildaten oder administrative Zugangsdaten einsehen oder modifizieren.
