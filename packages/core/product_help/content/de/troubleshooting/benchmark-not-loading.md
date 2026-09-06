---
id: benchmark-not-loading
version: 1
title: Fehlerbehebung bei nicht ladenden Benchmark-Clustern
locale: de
visibility: authenticated
contexts:
  - global
  - benchmarks
intents:
  - benchmark lädt nicht
  - benchmark-cluster fehler
  - fehlende benchmark-daten
  - vergleichsansicht leer
keywords:
  - benchmark
  - cluster
  - ladefehler
  - vergleich
  - gelöschtes mitglied
  - leeres cluster
suggested_prompts:
  - "Warum bleibt meine Benchmark-Cluster-Seite weiß oder lädt nicht?"
  - "Wie behebe ich Darstellungsfehler in Benchmark-Vergleichen?"
actions:
  - open_benchmarks
  - contact_support
related_articles:
  - project-not-visible
  - report-not-ready
  - contact-support
last_reviewed: 2026-09-05
---

## Short answer
Benchmark-Cluster laden nicht korrekt, wenn enthaltene Mitgliedsprojekte noch keine abgeschlossenen Analysen aufweisen, Anfragen ablaufen oder Verweise auf gelöschte Projekte existieren.

## Steps
1. Öffnen Sie die Übersicht Benchmarks im linken Hauptmenü.
2. Prüfen Sie auf der Cluster-Karte, wie viele Mitgliedsprojekte der Gruppe aktuell zugeordnet sind.
3. Öffnen Sie das Cluster; bleibt der Ladekreis dauerhaft sichtbar, prüfen Sie die Browser-Entwicklerkonsole.
4. Klicken Sie auf Cluster bearbeiten, um die Liste der Mitglieder einzusehen.
5. Stellen Sie sicher, dass alle Mitgliedsprojekte aktiv sind und mindestens einen fertigen Analyselauf besitzen.
6. Entfernen Sie fehlerhafte oder noch nicht analysierte Projekte und speichern Sie das Cluster ab.
7. Laden Sie die Benchmark-Ansicht neu.

## What happens next?
Die Benchmark-Engine berechnet die Vergleichs-Rankings, Kriterienmatrizen und Studiengangsabgleiche für alle gültigen Mitglieder neu und stellt die Diagramme wieder dar.

## Important notes
Das Löschen eines Benchmark-Clusters löscht niemals die darin enthaltenen Mitgliedsprojekte. Cluster stellen rein organisatorische Gruppierungen dar. Für aussagekräftige Peer-Rankings müssen alle Mitglieder analysiert sein.
