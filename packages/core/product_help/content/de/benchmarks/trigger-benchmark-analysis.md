---
id: trigger-benchmark-analysis
version: 1
title: Benchmark-Analyse ausführen
locale: de
visibility: authenticated
contexts:
  - benchmarks
intents:
  - Benchmark-Analyse starten
  - Cluster-Audit anstoßen
  - vergleichenden Lauf starten
  - Benchmark-Pipeline ausführen
keywords:
  - Analyse ausführen
  - Sammelaudit
  - Cluster-Pipeline
  - Vergleichslauf
  - Pipeline-Starts
  - Benchmarking
suggested_prompts:
  - "Wie starte ich eine Analyse für alle Projekte eines Benchmark-Clusters?"
  - "Was geschieht, wenn eine Benchmark-Analyse gestartet wird?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-analytics
  - benchmark-member-settings
  - benchmark-rankings
last_reviewed: 2026-09-05
---

## Short answer

Das Starten einer Benchmark-Analyse stößt automatisierte, koordinierte Pipeline-Läufe für alle Mitgliedshochschulen des Clusters an. Webseiten-Crawling, Dokumentenextraktion, OCR-Texterkennung für PDFs und die mehrkriterielle KI-Evaluierung laufen unter Berücksichtigung der globalen Limits geordnet im Hintergrund ab.

## Steps

1. Öffnen Sie Ihren Benchmark-Cluster in der Benchmark-Übersicht der Plattform.
2. Überprüfen Sie kurz die Mitgliederliste und die hinterlegten Pfade auf Vollständigkeit.
3. Klicken Sie oben rechts auf die Schaltfläche Cluster-Analyse starten.
4. Bestätigen Sie die Ausführung im Dialogfenster, um die Pipeline-Aufträge in die Warteschlange einzureihen.
5. Verfolgen Sie die Ausführung über die Fortschrittsbalken der einzelnen Mitgliedskarten.

## What happens next?

Für jedes Mitglied wird ein eigener Analyselauf mit den spezifischen Cluster-Pfadeinstellungen gestartet. Fortschrittsanzeigen visualisieren Crawling, PDF-Auswertung und Synthese. Nach Abschluss aktualisieren sich alle Ranglisten und Kriterien-Diagramme automatisch.

## Important notes

- Die Ausführung beachtet globale Worker-Limits, um eine Überlastung der Systemressourcen und Serverkapazitäten zu verhindern.
- Läuft für ein Mitglied bereits eine Analyse, werden die Läufe für die übrigen Mitglieder gestartet.
- Abgeschlossene Läufe aktualisieren sowohl die Historie des Einzelprojekts als auch die Benchmark-Gesamtübersicht.
- Ergebnisse stehen unmittelbar nach Fertigstellung für Bestenlisten und die Curriculum-Matrix bereit.
