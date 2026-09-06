---
id: copilot-conversation-history
version: 1
title: Verwalten des Copilot-Konversationsverlaufs
locale: de
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - konversationsverlauf
  - frühere chats anzeigen
  - copilot-sitzung fortsetzen
  - chat-verlaufsliste
keywords:
  - verlauf
  - konversationen
  - sitzungen
  - threads
  - chat fortsetzen
  - persistenz
suggested_prompts:
  - "Wo finde ich meine früheren Copilot-Konversationen?"
  - "Wie setze ich eine frühere Diskussion mit dem Copilot fort?"
actions:
  - open_dashboard
related_articles:
  - delete-conversation
  - copilot-data-retention
  - global-and-project-copilot
last_reviewed: 2026-09-05
---

## Short answer
Der Copilot speichert vergangene Konversationen dauerhaft, sodass Sie frühere Erklärungen, Zitate und Empfehlungen jederzeit einsehen oder fortführen können. Verläufe sind chronologisch sortiert und kontextbezogen gegliedert.

## Steps
1. Öffnen Sie die Copilot-Seitenleiste über das Chat-Symbol in der Kopfzeile.
2. Klicken Sie auf das Verlaufssymbol (Uhr) in der oberen Leiste des Copilot-Fensters.
3. Durchstöbern Sie die chronologische Liste früherer Chatsitzungen.
4. Klicken Sie auf einen Eintrag, um alle Nachrichten, Aktionskarten und Zitate wiederherzustellen.
5. Setzen Sie den Dialog mit einer neuen Frage fort oder klicken Sie auf Neuer Chat für einen leeren Verlauf.

## What happens next?
Beim Auswählen eines Eintrags lädt das System den gesamten Nachrichtenverlauf aus der Datenbank und stellt den interaktiven Kontext nahtlos im Chatfenster wieder her.

## Important notes
Projektbezogene Konversationen bleiben strikt dem jeweiligen Projekt zugeordnet. Im globalen Modus sehen Sie übergeordnete Chatsitzungen. Alle Konversationen bleiben erhalten, bis sie manuell gelöscht oder über Aufbewahrungsregeln bereinigt werden.
