---
id: delete-benchmark-cluster
version: 1
title: Benchmark-Cluster löschen
locale: de
visibility: authenticated
contexts:
  - benchmarks
intents:
  - Benchmark-Cluster löschen
  - Cluster entfernen
  - Benchmark-Gruppierung auflösen
  - Cluster löschen ohne Projektverlust
keywords:
  - Cluster löschen
  - Cluster-Gruppierung
  - Mitgliederprojekte erhalten
  - Datensicherheit
  - keine Projektlöschung
  - Gruppenauflösung
suggested_prompts:
  - "Was geschieht mit Mitgliedsprojekten, wenn ich einen Benchmark-Cluster lösche?"
  - "Wie lösche ich einen Benchmark-Cluster sicher?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-settings
  - benchmark-cluster
  - remove-project-from-benchmark
last_reviewed: 2026-09-05
---

## Short answer

Das Löschen eines Benchmark-Clusters löscht AUSSCHLIESSLICH die vergleichende Cluster-Gruppierung und deren Mitgliedschaftsdaten. Es löscht NIEMALS die zugrundeliegenden Mitgliedsprojekte, gecrawlten Webseiten, Snapshots oder Analyseläufe. Alle Projekte bleiben vollständig erhalten, unverändert und im System aktiv nutzbar.

## Steps

1. Öffnen Sie den Benchmark-Cluster und navigieren Sie zum Bereich Einstellungen.
2. Scrollen Sie zum Gefahrenbereich (Danger Zone) am Ende der Seite.
3. Klicken Sie auf die Schaltfläche Benchmark-Cluster löschen.
4. Geben Sie zur Bestätigung den genauen Namen des Clusters in das Eingabefeld ein.
5. Klicken Sie auf Cluster endgültig löschen, um den Löschvorgang zu vollziehen.

## What happens next?

Die Cluster-Gruppe, vergleichende Ranglisten und Mitgliedschafts-Overrides werden aus der Datenbank entfernt. Sie werden automatisch zurück zur Benchmark-Übersichtsseite geleitet.

## Important notes

- WICHTIGE INVARIANTE: Das Löschen eines Benchmark-Clusters löscht NIEMALS Mitgliedsprojekte, URLs oder Analysehistorien.
- Sämtliche beteiligten Hochschulprojekte bleiben in der Projektübersicht uneingeschränkt erhalten und nutzbar.
- Copilot darf aus Sicherheitsgründen weder Cluster noch Projekte löschen; Löschungen müssen manuell in den Einstellungen erfolgen.
- Cluster können bei Bedarf jederzeit neu angelegt werden, da alle Projektdaten erhalten bleiben.
