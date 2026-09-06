---
id: recommendation-priority
version: 1
title: Prioritätsstufen von Empfehlungen verstehen
locale: de
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - prioritätsstufen von empfehlungen
  - was zuerst bearbeiten
  - hohe mittlere niedrige priorität
  - aufgaben priorisieren
keywords:
  - priorität
  - hohe priorität
  - mittlere priorität
  - niedrige priorität
  - triage
  - punkteeinfluss
suggested_prompts:
  - "Wie legt GEOlyse die Priorität von Aufgaben fest?"
  - "Was macht eine Empfehlung hochprioritär?"
  - "Sollte ich alle Aufgaben mit hoher Priorität zuerst lösen?"
actions:
  - open_recommendations
related_articles:
  - recommendations-overview
  - mark-task-done
  - low-score
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse stuft Empfehlungen in die Prioritätsstufen Hoch, Mittel und Niedrig ein, basierend auf deren Gewichtung innerhalb des GEO-Scores und ihrem Potenzial, Zitate in generativen KI-Suchmaschinen zu ermöglichen oder zu blockieren.

## Steps

1. Rufen Sie den Bereich **Empfehlungen** innerhalb Ihres Projekts auf.
2. Beachten Sie die farbigen Prioritätsabzeichen: Rot für **Hoch**, Gelb für **Mittel** und Blau für **Niedrig**.
3. Filtern Sie nach **Hohe Priorität**, um kritische Hindernisse wie unlesbare PDF-Texte, fehlende Fristen oder fehlende Zitationssignale sofort anzugehen.
4. Bearbeiten Sie Aufgaben mit **Mittlerer Priorität**, um Lesbarkeit, Zwischenüberschriften und Modulbeschreibungen zu verbessern.
5. Planen Sie Aufgaben mit **Niedriger Priorität** für reguläre redaktionelle Pflegemaßnahmen wie Metadaten-Feinschliff ein.

## What happens next?

Die Konzentration auf hochprioritäre Aufgaben behebt rasch die stärksten Punktabzüge und führt Ihr Projekt am schnellsten aus dem Bereich mit Handlungsbedarf heraus.

## Important notes

- Aufgaben mit hoher Priorität markieren wesentliche Extraktions- oder Nachweisdefizite, die KI-Modelle am Zitieren Ihrer Inhalte hindern.
- Auch mittlere und niedrige Aufgaben stärken die langfristige institutionelle Autorität und sollten systematisch abgearbeitet werden.
- Prioritäten werden in Stufe 5 der Pipeline deterministisch anhand von Kriteriengewichten und Seitenbedeutung ermittelt.
