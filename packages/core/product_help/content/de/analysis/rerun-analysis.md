---
id: rerun-analysis
version: 1
title: Vollständige Neuanalyse (Rerun) durchführen
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Neuanalyse durchführen
  - Vollständigen Re-Audit auslösen
  - Website nach Änderungen neu scannen
  - Unterschied Rerun und Retry
keywords:
  - Rerun
  - Neuaudit
  - Reanalyse
  - Aktualisierter Inhalt
  - Website-Änderungen
  - Neuer Lauf
  - Historie
suggested_prompts:
  - "Wann sollte ich einen Rerun für mein Projekt auslösen?"
  - "Wie unterscheidet sich ein Rerun von einem Retry?"
actions:
  - start_analysis
  - open_history
  - open_project_overview
related_articles:
  - retry-failed-analysis
  - start-analysis
  - active-run-conflict
last_reviewed: 2026-09-05
---

## Short answer

Ein Rerun (Neuanalyse) startet einen vollständigen, neuen Analysezyklus von Grund auf und erfasst alle aktuellen Website-Inhalte neu, um Optimierungserfolge sichtbar zu machen.

## Steps

1. Veröffentlichen Sie Ihre inhaltlichen oder strukturellen Änderungen auf Ihrer Live-Website.
2. Wechseln Sie zur Projektübersicht oder zur Analysehistorie Ihres Projekts.
3. Klicken Sie im oberen Aktionsmenü auf Analyse starten bzw. Neuanalyse durchführen.
4. Bestätigen Sie den Dialog, um einen frischen Pipelinelauf anzustoßen.
5. Verfolgen Sie die fünf Stufen beim erneuten Abruf und der Evaluierung aller Inhalte.

## What happens next?

Im Gegensatz zum Retry, der lediglich fehlgeschlagene Stufen auf bestehenden Snapshots wiederholt, startet ein Rerun vollständig bei Stufe 1 Discovery. Der Crawler liest Sitemaps neu aus, ruft aktuelle HTML- und PDF-Inhalte ab, registriert veränderte Text-Hashes und bewertet alle Seiten per LLM neu. Nach Abschluss von Stufe 5 (Synthese) werden aktualisierte GEO-Scores und neue Aufgaben berechnet, die den direkten Vorher-Nachher-Vergleich zu früheren Läufen ermöglichen.

## Important notes

- Starten Sie einen Rerun idealerweise nach Umsetzung von Empfehlungen, um die Wirksamkeit zu überprüfen.
- Ein Rerun durchläuft alle fünf Phasen vollständig und beansprucht entsprechende Crawler- und Modell-Ressourcen.
- Bisherige Läufe bleiben unverändert in der Historie erhalten und ermöglichen historische Trendkurven.
- Ein Rerun kann erst gestartet werden, wenn vorangegangene Läufe einen Endzustand erreicht haben.
