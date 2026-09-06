---
id: active-pipeline-run
version: 1
title: Auflösen von Konflikten durch aktive Pipeline-Läufe
locale: de
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - aktiver pipeline-lauf konflikt
  - analyse kann nicht gestartet werden
  - lauf bereits aktiv
  - nebenläufigkeitsfehler
keywords:
  - aktiver lauf
  - konflikt
  - warteschlange
  - in bearbeitung
  - nebenläufigkeit
  - lauf abbrechen
suggested_prompts:
  - "Warum ist die Schaltfläche Analyse starten deaktiviert?"
  - "Wie breche ich einen hängengebliebenen Pipeline-Lauf ab?"
actions:
  - open_history
related_articles:
  - analysis-failed
  - slow-analysis
  - pending-actions
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse erlaubt pro Projekt jeweils nur einen aktiven Pipeline-Lauf. Die Schaltfläche Analyse starten ist gesperrt, solange ein Lauf den Status In Warteschlange oder In Bearbeitung aufweist, um Datenkonflikte zu vermeiden.

## Steps
1. Rufen Sie den Reiter Analyse-Verlauf im betroffenen Projekt auf.
2. Kontrollieren Sie den obersten Eintrag der Liste auf ein blaues Statusabzeichen In Bearbeitung oder ein gelbes Warteschlangen-Symbol.
3. Öffnen Sie den aktiven Lauf, um den Fortschritt der fünf Pipeline-Stufen in Echtzeit zu verfolgen.
4. Schreitet die Analyse regulär voran, warten Sie den Abschluss von Stufe 5 (Synthese) ab.
5. Sollte der Lauf durch Worker-Ausfall blockiert sein, klicken Sie auf die rote Schaltfläche Analyse abbrechen.
6. Bestätigen Sie den Abbruchdialog, um die Projektsperre aufzuheben.

## What happens next?
Der Abbruch weist Prefect an, alle laufenden Teilaufgaben kontrolliert zu beenden. Der Status wechselt zu Abgebrochen und die Schaltfläche zum Starten neuer Analysen wird sofort freigegeben.

## Important notes
Versuchen Sie nicht, parallele Analysen über mehrere Browser-Tabs zu erzwingen. Gleichzeitige Audits derselben Domain können zu IP-Sperren auf Zielservern führen und verfälschen historische Bewertungsverläufe.
