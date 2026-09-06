---
id: remove-project-from-benchmark
version: 1
title: Projekte aus einem Benchmark-Cluster entfernen
locale: de
visibility: authenticated
contexts:
  - benchmarks
intents:
  - Projekt aus Benchmark entfernen
  - Mitglied aus Cluster lösen
  - Projekt im Benchmark löschen
  - Mitbewerber abkoppeln
keywords:
  - Projekt entfernen
  - Mitglied lösen
  - Mitgliedschaft löschen
  - Datenerhalt
  - Cluster-Einstellungen
  - abkoppeln
suggested_prompts:
  - "Löscht das Entfernen eines Projekts aus einem Cluster das eigentliche Projekt?"
  - "Wie entferne ich ein Mitgliedsprojekt aus einem Cluster?"
actions:
  - open_benchmarks
related_articles:
  - add-project-to-benchmark
  - benchmark-settings
  - delete-benchmark-cluster
last_reviewed: 2026-09-05
---

## Short answer

Das Entfernen eines Projekts aus einem Benchmark-Cluster löst ausschließlich dessen Mitgliedschaft in dieser spezifischen Vergleichsgruppe. Das zugrundeliegende Projekt, alle gecrawlten Webseiten, Text-Snapshots und die gesamte historische Analyse-Historie bleiben zu 100 % erhalten und können weiterhin uneingeschränkt genutzt werden.

## Steps

1. Öffnen Sie den betreffenden Benchmark-Cluster und wechseln Sie in die Cluster-Einstellungen.
2. Scrollen Sie nach unten zur Mitgliederliste aller teilnehmenden Hochschulen.
3. Klicken Sie beim gewünschten Projekt auf das Symbol Mitglied entfernen (Mülleimer oder Entkoppeln).
4. Bestätigen Sie das Lösen der Verknüpfung im angezeigten Dialogfenster.
5. Prüfen Sie die aktualisierte Mitgliederübersicht zur Bestätigung der geänderten Zusammensetzung.

## What happens next?

Die Mitgliedschaftsbeziehung wird aufgehoben und das Projekt erscheint nicht mehr in den Ranglisten oder Diagrammen dieses Clusters. Das Projekt selbst bleibt in der Hauptansicht unter Projekte uneingeschränkt mit allen Audits verfügbar.

## Important notes

- Das Entfernen aus einem Cluster löscht niemals das eigentliche Projekt, dessen Webseiten, Snapshots oder Prüfberichte.
- Wird die Primäreinrichtung entfernt, bestimmen Sie anschließend ein anderes Mitglied als Primärprojekt für korrekte Gap-Analysen.
- Das entfernte Projekt kann dem Cluster jederzeit ohne Datenverlust oder Neuanlage wieder hinzugefügt werden.
- Mitgliedsspezifische Pfad-Overrides werden beim Entfernen bereinigt, während globale Projekteinstellungen unverändert bleiben.
