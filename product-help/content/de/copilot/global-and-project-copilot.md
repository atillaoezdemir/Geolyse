---
id: global-and-project-copilot
version: 1
title: Globaler Modus im Vergleich zum projektbezogenen Copilot
locale: de
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - globaler vs projekt copilot
  - copilot kontextmodus
  - copilot bereich wechseln
  - projektspezifischer assistent
keywords:
  - globaler copilot
  - projekt copilot
  - bereich
  - kontext
  - modus
  - isolation
suggested_prompts:
  - "Worin liegt der Unterschied zwischen globalem und projektbezogenem Copilot?"
  - "Woher weiß der Copilot, welches Projekt ich gerade ansehe?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - copilot-overview
  - copilot-conversation-history
  - pending-actions
last_reviewed: 2026-09-05
---

## Short answer
Der Copilot arbeitet in zwei Betriebsmodi: Der globale Modus bietet übergreifende Orientierung, allgemeine Hilfe und Benchmark-Analysen; der projektbezogene Modus liefert detaillierte Einblicke in ein spezifisches Projektaudit und dessen Einzelseiten.

## Steps
1. Achten Sie auf die Statusplakette ganz oben in der Copilot-Seitenleiste.
2. Befinden Sie sich auf dem globalen Dashboard, in Benchmarks oder Aufgaben, ist der Globale Modus aktiv.
3. Öffnen Sie ein konkretes Projekt aus der Projektliste.
4. Die Plakette wechselt automatisch auf Projektmodus und blendet den Projektnamen ein.
5. Stellen Sie gezielte Fragen zu Crawl-Ergebnissen, Kriteriennoten oder PDF-Befunden dieser Webseite.
6. Kehren Sie zum Haupt-Dashboard zurück, um wieder allgemeine Fragen zu stellen.

## What happens next?
Im Projektmodus bezieht der Copilot seine Antworten ausschließlich aus den Daten dieser Projekt-ID. Im globalen Modus stehen allgemeine Konzepte und clusterübergreifende Vergleiche im Vordergrund.

## Important notes
Projektspezifische Aktionen (wie das Starten einer Analyse oder das Aktualisieren von Empfehlungen) stehen nur im projektbezogenen Modus zur Verfügung. Konversationsverläufe werden zwischen Projekten sauber getrennt.
