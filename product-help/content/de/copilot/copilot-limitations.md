---
id: copilot-limitations
version: 1
title: Sicherheitsgrenzen und unzulässige Aktionen des Copilot
locale: de
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot einschränkungen
  - was copilot nicht kann
  - verbotene copilot aktionen
  - copilot sicherheitsgrenzen
keywords:
  - einschränkungen
  - sicherheitsgrenzen
  - unzulässig
  - schutzregeln
  - sicherheit
  - verbotene aktionen
suggested_prompts:
  - "Welche Aktionen darf der Copilot keinesfalls ausführen?"
  - "Kann der Copilot ein Projekt löschen oder Passwörter zurücksetzen?"
actions:
  - open_account
  - open_dashboard
related_articles:
  - pending-actions
  - copilot-overview
  - permission-problem
last_reviewed: 2026-09-05
---

## Short answer
Der Copilot unterliegt strengen Sicherheitsgrenzen: Er kann niemals Projekte löschen, Passwörter ändern, API-Schlüssel oder Umgebungsvariablen preisgeben, Crawler-Limits direkt manipulieren oder externe Systeme abfragen.

## Steps
1. Bitten Sie den Copilot um die Durchführung einer bestimmten Systemaufgabe.
2. Handelt es sich um eine erlaubte Aktion (z. B. Analysestart), erstellt er eine bestätigungspflichtige Aktionskarte.
3. Fordern Sie die Löschung eines Projekts an, lehnt der Copilot ab und verweist auf die Projekteinstellungen.
4. Bitten Sie um die Änderung des Passworts, führt der Copilot zur Kontoverwaltung.
5. Versuchen Sie, System-Tokens oder Geheimnisse abzufragen, verweigert der Copilot die Antwort aus Sicherheitsgründen.

## What happens next?
Wird eine unzulässige Aktion angefordert, blockiert das System den Befehl vor dem Absenden an die API und erklärt verständlich, wie Sie die Änderung manuell auf der entsprechenden Seite durchführen können.

## Important notes
Diese Einschränkungen sind fest in der API verankert und können auch durch Prompt-Injection nicht umgangen werden. Destruktive Aktionen erfordern stets die persönliche Ausführung durch den Administrator auf den vorgesehenen Masken.
