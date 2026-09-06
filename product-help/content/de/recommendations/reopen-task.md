---
id: reopen-task
version: 1
title: Erledigte oder verworfene Aufgaben wieder öffnen
locale: de
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - aufgabe wieder öffnen
  - verworfene empfehlung reaktivieren
  - archivierte aufgabe wiederherstellen
  - status zurücksetzen auf offen
keywords:
  - wieder öffnen
  - reaktivieren
  - wiederherstellen
  - archiv
  - aufgabenstatus
  - offene aufgaben
suggested_prompts:
  - "Wie öffne ich eine versehentlich erledigte Aufgabe wieder?"
  - "Wo finde ich verworfene Empfehlungen zur Reaktivierung?"
  - "Was passiert mit der Lösungsquote beim Wiedereröffnen?"
actions:
  - open_recommendations
related_articles:
  - mark-task-done
  - dismiss-task
  - recommendation-status
last_reviewed: 2026-09-05
---

## Short answer

Sie können jede erledigte oder verworfene Empfehlung jederzeit reaktivieren, indem Sie im Reiter für erledigte Aufgaben die Option „Wieder öffnen“ wählen, wodurch der Eintrag in die aktive Arbeitsliste zurückkehrt.

## Steps

1. Wechseln Sie in Ihrem Projekt in den Bereich **Empfehlungen**.
2. Klicken Sie am oberen Rand der Liste auf den Reiter **Erledigte Aufgaben**.
3. Suchen Sie nach der gewünschten Aufgabe mithilfe des Suchfelds oder der URL-Filter.
4. Klicken Sie auf die Schaltfläche **Wieder öffnen** (Pfeilsymbol gegen den Uhrzeigersinn).
5. Kehren Sie zum Reiter **Alle Seiten** oder **Handlungsbedarf** zurück, um die wieder geöffnete Aufgabe zu bearbeiten.

## What happens next?

Der Status der Empfehlung wechselt sofort zurück auf „Offen“, und die Lösungsquote Ihres Projekts wird automatisch entsprechend neu berechnet.

## Important notes

- Das Wiedereröffnen ist nützlich, wenn frühere Optimierungen durch CMS-Updates versehentlich überschrieben wurden.
- Die Reaktivierung verändert keine historischen Analyseläufe, sondern aktualisiert ausschließlich die operative Aufgabenliste.
- Reaktivierte Aufgaben werden bei den regulären redaktionellen Arbeitszyklen wieder wie gewohnt berücksichtigt.
