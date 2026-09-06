---
id: permission-problem
version: 1
title: Beheben von Fehlern durch Zugriffsverweigerung
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - zugriff verweigert fehler
  - http 403 verboten admin
  - berechtigungsproblem
  - kann admin-bereich nicht öffnen
keywords:
  - berechtigung
  - zugriff verweigert
  - http 403
  - verboten
  - admin-rolle
  - autorisierung
suggested_prompts:
  - "Warum erhalte ich im Admin-Bereich die Meldung Zugriff verweigert?"
  - "Wie stelle ich volle administrative Berechtigungen wieder her?"
actions:
  - open_account
  - open_dashboard
related_articles:
  - login-problem
  - session-expired
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Fehlermeldungen wie Zugriff verweigert oder HTTP 403 Forbidden treten auf, wenn eine Anfrage an geschützte administrative Endpunkte (wie KI-Pipeline-Admin oder Site-Fetch) ohne gültiges Administrator-Token gesendet wird.

## Steps
1. Notieren Sie sich die konkrete Ansicht, auf der die Zugriffsverweigerung aufgetreten ist.
2. Öffnen Sie die Kontoverwaltung im linken Hauptmenü, um Ihr aktives Sitzungsprofil zu überprüfen.
3. Weist das Profil einen fehlerhaften Status auf, klicken Sie auf Abmelden, um veraltete lokale Tokens zu bereinigen.
4. Melden Sie sich mit den primären Administrator-Zugangsdaten sorgfältig neu an.
5. Rufen Sie die gewünschte Administrationsseite (KI-Pipeline-Admin oder Site-Fetch) erneut auf.
6. Bleibt der Fehler bestehen, löschen Sie bitte die Cookies Ihres Browsers für die Anwendungsdomain und loggen Sie sich frisch ein.

## What happens next?
Die Neuanmeldung stellt ein frisches Administrator-JWT-Token aus und schaltet sofort alle geschützten Verwaltungsbereiche, Systemgrenzen und Werkzeuge wieder frei.

## Important notes
GEOlyse nutzt ein striktes Single-Admin-Modell ohne mehrstufige Mandanten- oder Leserollen. Es existieren keine eingeschränkten Benutzerkonten; mit dem Administrator-Konto stehen Ihnen grundsätzlich alle Systembereiche uneingeschränkt offen.
