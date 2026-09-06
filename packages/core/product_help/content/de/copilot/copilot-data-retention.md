---
id: copilot-data-retention
version: 1
title: Datenaufbewahrung und Datenschutz beim Copilot
locale: de
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot datenaufbewahrung
  - copilot datenschutz
  - wie lange werden chats gespeichert
  - automatische chatbereinigung
keywords:
  - aufbewahrung
  - datenschutz
  - bereinigung
  - lebenszyklus
  - sicherheit
  - single-admin
suggested_prompts:
  - "Wie lange bleiben Copilot-Konversationen in der Datenbank gespeichert?"
  - "Werden meine Chatdaten zum Training externer KI-Modelle verwendet?"
actions:
  - open_dashboard
  - open_account
related_articles:
  - copilot-conversation-history
  - delete-conversation
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Konversationsdaten des Copilot unterliegen automatisierten betrieblichen Aufbewahrungsregeln. Geplante Hintergrundprozesse bereinigen veraltete Chatsitzungen in regelmäßigen Intervallen, während alle Audit-Daten, berechnete Kriteriennoten, Belege und Berichte dauerhaft und unveränderlich erhalten bleiben.

## Steps
1. Prüfen Sie die Aufbewahrungsrichtlinien Ihrer Organisation in der Kontoverwaltung oder Systemdokumentation.
2. Laufende Chats werden während aktiver Projektphasen lokal in der Datenbank vorgehalten und dem jeweiligen Arbeitskontext zugeordnet.
3. Automatisierte Prefect-Bereinigungs-Flows identifizieren und löschen abgelaufene Konversationen anhand konfigurierter Aufbewahrungsfristen.
4. Zur sofortigen und rückstandsfreien Entfernung vertraulicher Fragen nutzen Sie die manuelle Löschfunktion im Konversationsverlauf.
5. Vergewissern Sie sich, dass Projekt-Scorecards, Textbelege und formale Berichte bei der Bereinigung vollständig unberührt bleiben.

## What happens next?
Nach Ablauf der definierten Aufbewahrungsfrist entfernen Hintergrundjobs veraltete Copilot-Nachrichten und Aktions-Tokens vollständig und ohne jegliche Beeinträchtigung des laufenden Analysebetriebs.

## Important notes
Copilot-Anfragen verbleiben sicher innerhalb Ihrer eigenen Serverinstanz. Eingaben werden niemals zum Training öffentlicher Basismodelle herangezogen oder an unbefugte Dritte weitergegeben, um universitären Datenschutzstandards vollauf zu genügen.
