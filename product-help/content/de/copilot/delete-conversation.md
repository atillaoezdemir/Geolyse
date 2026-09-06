---
id: delete-conversation
version: 1
title: Löschen von Copilot-Konversationen und Bereinigen des Verlaufs
locale: de
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot-konversation löschen
  - chat-verlauf leeren
  - nachrichten-thread entfernen
  - copilot-nachrichten löschen
keywords:
  - chat löschen
  - verlauf leeren
  - konversation entfernen
  - sitzung löschen
  - datenschutz
suggested_prompts:
  - "Wie lösche ich einen Konversationsverlauf im Copilot?"
  - "Macht das Löschen eines Chats zuvor bestätigte Aktionen rückgängig?"
actions:
  - open_dashboard
related_articles:
  - copilot-conversation-history
  - copilot-data-retention
  - copilot-limitations
last_reviewed: 2026-09-05
---

## Short answer
Sie können einzelne Copilot-Konversationen jederzeit dauerhaft aus der Verlaufsleiste löschen, um Übersichtlichkeit zu wahren und gespeicherte Chat-Nachrichten vollständig aus der Datenbank zu entfernen.

## Steps
1. Öffnen Sie die Copilot-Seitenleiste und klicken Sie auf das Verlaufssymbol in der oberen Leiste.
2. Bewegen Sie den Mauszeiger über den Konversationseintrag, den Sie entfernen möchten.
3. Klicken Sie auf das rote Papierkorbsymbol (Löschen) am rechten Rand des Eintrags.
4. Lesen Sie den Bestätigungsdialog, der darauf hinweist, dass dieser Schritt unwiderruflich ist.
5. Bestätigen Sie den Vorgang mit einem Klick auf Löschen.
6. Der Eintrag wird sofort entfernt und das aktive Chatfenster wird in den Anfangszustand zurückgesetzt.

## What happens next?
Der Konversationsdatensatz, sämtliche zugehörigen Nachrichten und Metadaten zu Aktionen werden unwiderruflich aus der Datenbank gelöscht.

## Important notes
Das Löschen einer Konversation macht bereits bestätigte und ausgeführte Aktionen (wie gestartete Pipeline-Läufe oder geänderte Aufgaben) nicht rückgängig. Projektergebnisse, Noten und Berichte bleiben vollkommen unberührt.
