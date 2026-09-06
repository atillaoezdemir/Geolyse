---
id: navigation-actions
version: 1
title: Interaktive Navigationsaktionen im Copilot
locale: de
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - navigationsaktionen
  - schnellsprung-buttons
  - seite aus copilot öffnen
  - copilot aktionsschaltflächen
keywords:
  - navigation
  - aktionen
  - schaltflächen
  - direktlink
  - routing
  - registry
suggested_prompts:
  - "Wie funktionieren die Navigationsbuttons im Copilot?"
  - "Kann der Copilot mich direkt zur Einstellungsseite leiten?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - pending-actions
  - confirm-or-cancel-action
  - suggested-prompts
last_reviewed: 2026-09-05
---

## Short answer
Der Copilot bindet interaktive Navigationsschaltflächen direkt in seine Nachrichten ein. Damit springen Sie mit einem Klick auf relevante Plattformseiten—wie Analyse-Verlauf, Einstellungen oder Benchmarks—ohne manuelle Menüsuche.

## Steps
1. Fragen Sie den Copilot, wo sich eine bestimmte Einstellung, ein Bericht oder eine Notenübersicht befindet.
2. Beachten Sie die unter dem Antworttext angezeigten Aktionsschaltflächen (wie etwa „Projekteinstellungen öffnen“ oder „Analyse-Verlauf öffnen“).
3. Klicken Sie auf den gewünschten Navigationsbutton für Ihren nächsten Arbeitsschritt.
4. Der Hauptarbeitsbereich wechselt sofort und flüssig zur angeforderten Bildschirmansicht.
5. Ihre Copilot-Sitzung bleibt in der rechten Leiste geöffnet, sodass Sie nahtlos weitere Fragen stellen können.

## What happens next?
Das Router-System wechselt zur Zielansicht, öffnet den relevanten Reiter und wendet eventuelle Filter für das aktive Projekt automatisch im Hintergrund an.

## Important notes
Alle Navigationsbuttons entstammen der offiziellen Action-Registry der Plattform. Dadurch ist sichergestellt, dass Links stets gültig und berechtigt sind. Im Projektmodus wird die ID des aktuellen Projekts automatisch in die Zieladresse integriert.
