---
id: benchmark-member-limits
version: 1
title: URL- und Tiefenbegrenzungen für Benchmark-Mitglieder
locale: de
visibility: authenticated
contexts:
  - benchmarks
intents:
  - Crawl-Limits für Mitglied festlegen
  - maximale URLs im Benchmark konfigurieren
  - Tiefenlimit für Mitglied
  - PDF-Limits pro Mitglied anpassen
keywords:
  - Mitgliederlimits
  - maximale URLs
  - maximale Tiefe
  - maximale PDFs
  - Crawl-Einschränkungen
  - ausgewogenes Audit
suggested_prompts:
  - "Wie sorgen URL-Limits für faire Benchmark-Vergleiche?"
  - "Wo konfiguriere ich maximale Tiefe und URLs für ein Mitglied?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-member-settings
  - benchmark-member-crawl-scope
  - trigger-benchmark-analysis
last_reviewed: 2026-09-05
---

## Short answer

Mitgliederlimits definieren Obergrenzen für Seitenzahlen, Crawl-Tiefe und verlinkte PDFs pro Hochschule im Benchmark. Einheitliche Limits stellen sicher, dass alle Hochschulen mit vergleichbarer Stichprobengröße neutral auditiert werden.

## Steps

1. Öffnen Sie die Cluster-Einstellungen im gewünschten Benchmark.
2. Wählen Sie bei der entsprechenden Hochschule Mitgliedskonfiguration bearbeiten.
3. Tragen Sie die Maximale URL-Anzahl ein (z. B. 25 oder 50 Seiten).
4. Legen Sie die Maximale Crawl-Tiefe fest (z. B. 3 Klickeckebenen ab Startseite).
5. Begrenzen Sie die Maximale PDF-Anzahl (z. B. 5 Dokumente für Modulhandbücher und Studienpläne).
6. Klicken Sie auf Konfiguration speichern.

## What happens next?

Der Crawler stoppt die Erfassung, sobald das eingestellte Limit erreicht ist. Dadurch entstehen gleichwertige, statistisch ausgewogene Datensätze für alle beteiligten Mitbewerber.

## Important notes

- Standard-Vorlagen nutzen typischerweise 25 URLs, Tiefe 3 und 5 PDFs für schnelle und aussagekräftige Benchmarks.
- Einheitliche Limits verhindern, dass extrem umfangreiche Hochschulportale kleinere Fachbereichsseiten verzerren.
- Die Limits gelten ausschließlich für Analysen, die aus diesem Benchmark-Cluster angestoßen werden.
