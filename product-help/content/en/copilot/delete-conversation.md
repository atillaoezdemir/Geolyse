---
id: delete-conversation
version: 1
title: Deleting Copilot Conversations and Clearing History
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - delete copilot conversation
  - clear chat history
  - remove conversation thread
  - erase copilot messages
keywords:
  - delete chat
  - clear history
  - erase conversation
  - remove session
  - privacy
suggested_prompts:
  - "How do I delete a conversation thread in Copilot?"
  - "Does deleting a chat undo actions I confirmed in it?"
actions:
  - open_dashboard
related_articles:
  - copilot-conversation-history
  - copilot-data-retention
  - copilot-limitations
last_reviewed: 2026-09-05
---

## Short answer
You can permanently delete individual Copilot conversation sessions from the history sidebar to maintain a clean workspace and remove stored chat records from the database.

## Steps
1. Open the Copilot drawer and click the History icon in the top header.
2. Locate and hover over the conversation thread you want to remove.
3. Click the red trash can (Delete) icon on the right side of the session item.
4. Review the confirmation modal warning that this deletion is immediate and irreversible.
5. Click Delete to confirm the removal.
6. The conversation disappears immediately from your list, and the active chat area resets.

## What happens next?
The conversation record, all associated chat messages, and resolved pending action metadata are purged permanently from the platform database.

## Important notes
Deleting a conversation does not reverse operations that were previously confirmed and executed (such as pipeline runs, status updates, or generated reports). Project audit data, score records, and formal reports remain completely unaffected.
