---
id: reanalyze-after-fix
version: 1
title: Optimierungen durch erneute Analyse überprüfen
locale: de
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - nach änderung neu analysieren
  - empfehlungen verifizieren
  - score nach webseiten änderung aktualisieren
  - pipeline neuberechnung starten
keywords:
  - re-analyse
  - verifikation
  - pipeline durchlauf
  - score neuberechnung
  - seitenanalyse
  - korrekturen bestätigen
suggested_prompts:
  - "Warum muss ich nach Korrekturen eine erneute Analyse starten?"
  - "Wie überprüfe ich, ob Inhaltsänderungen den Score verbessert haben?"
  - "Sollte ich eine Einzelseiten-Analyse oder einen Gesamtlauf starten?"
actions:
  - open_recommendations
  - start_analysis
related_articles:
  - mark-task-done
  - score-update-timing
  - score-change
last_reviewed: 2026-09-05
---

## Short answer

Eine erneute Analyse ist nach CMS-Korrekturen zwingend erforderlich, da GEOlyse die Live-Inhalte Ihrer Website auswertet; Ihr GEO-Score und der Status verifizierter Aufgaben aktualisieren sich erst, wenn die Pipeline die geänderten Seiten neu erfasst und bewertet.

## Steps

1. Veröffentlichen Sie alle redaktionellen, strukturellen und technischen Anpassungen live auf Ihrem Webserver.
2. Für Änderungen an einer einzelnen URL klicken Sie auf **Seite neu bewerten** im Kopfbereich des betreffenden URL-Akkordeons.
3. Für seitenübergreifende Überarbeitungen klicken Sie in der Projektkopfzeile auf **Analyse starten**.
4. Warten Sie den Durchlauf der Pipeline über die Stufen Extraktion, LLM-Scoring und Synthese ab.
5. Öffnen Sie nach Abschluss den Reiter **GEO-Score**, um den Punktezuwachs zu überprüfen und bestätigte Aufgaben im Archiv einzusehen.

## What happens next?

Die Pipeline bewertet die frischen Textstände anhand aller sechs Kriterien, archiviert erfolgreich gelöste Aufgaben automatisch und aktualisiert Ihren Gesamtwert.

## Important notes

- Änderungen in externen Redaktionssystemen wirken sich auf GEOlyse erst aus, wenn der Crawler die Seiten erfasst und bewertet hat.
- Die Einzelseitenanalyse liefert Ergebnisse in ein bis zwei Minuten, während Gesamtläufe auch alle Benchmark-Vergleiche neu berechnen.
- Bleibt ein gemeldetes Problem trotz Bearbeitung bestehen, verbleibt die Empfehlung im Status „Offen“.
