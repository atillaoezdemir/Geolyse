---
id: copilot-conversation-history
version: 1
title: Managing Copilot Conversation History
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - conversation history
  - view past chats
  - resume copilot session
  - chat history list
keywords:
  - history
  - conversations
  - sessions
  - threads
  - resume chat
  - persistence
suggested_prompts:
  - "Where can I find my past Copilot conversation sessions?"
  - "How do I resume an earlier discussion with Copilot?"
actions:
  - open_dashboard
related_articles:
  - delete-conversation
  - copilot-data-retention
  - global-and-project-copilot
last_reviewed: 2026-09-05
---

## Short answer
Copilot stores past conversation threads, allowing you to review previous explanations, revisit citations, and resume earlier discussions. Histories are organized chronologically and scoped to your active workspace mode.

## Steps
1. Open the Copilot drawer by clicking the chat icon in the header.
2. Click the History icon (clock symbol) located in the Copilot top bar.
3. Browse the chronological list of previous conversation sessions.
4. Click on any past conversation title to reload its messages, action cards, and citations into the drawer view.
5. Continue the discussion by typing a new message, or click the New Chat button to start a fresh thread.

## What happens next?
Selecting a session retrieves the entire message thread from the database and restores the complete interactive context, enabling seamless follow-up inquiries.

## Important notes
Project-scoped conversations remain strictly isolated to the project in which they occurred. When in Global Mode, the history displays cross-project sessions. All conversations are preserved until manually deleted or cleaned up by retention policies.
