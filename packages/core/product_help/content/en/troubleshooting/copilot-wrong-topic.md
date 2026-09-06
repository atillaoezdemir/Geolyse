---
id: copilot-wrong-topic
version: 1
title: Correcting Misrouted Copilot Responses
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot wrong topic
  - irrelevant copilot answer
  - copilot misrouted query
  - disambiguate copilot query
keywords:
  - wrong topic
  - misrouted
  - disambiguation
  - clarification
  - intent
  - precision
suggested_prompts:
  - "What should I do if Copilot answers about the wrong feature?"
  - "How do I disambiguate broad search questions in Copilot?"
actions:
  - open_dashboard
related_articles:
  - copilot-no-answer
  - suggested-prompts
  - ask-a-question
last_reviewed: 2026-09-05
---

## Short answer
Copilot may misroute an answer when a query is overly concise or uses ambiguous terms (such as "status" or "score") that appear across multiple functional areas like Projects, Analysis, or Benchmarks.

## Steps
1. Read the title of the help article cited at the bottom of Copilot's response.
2. Identify the ambiguity: did you mean Project Status (Active/Archived) or Pipeline Analysis Status (Queued/Running)?
3. Submit a clarifying follow-up message that explicitly states the target domain (for example, "Explain project lifecycle status, not pipeline run status").
4. Alternatively, click one of the suggested prompt chips beneath the answer to jump directly to the intended topic.
5. Review the corrected response.

## What happens next?
The disambiguated prompt triggers high-confidence intent matching against the correct documentation article, replacing irrelevant citations with accurate domain guidance.

## Important notes
Including domain nouns (such as "formal report", "crawl depth", or "benchmark cluster") eliminates ambiguity. In project contexts, specifying the page or PDF name also helps narrow down answers immediately.
