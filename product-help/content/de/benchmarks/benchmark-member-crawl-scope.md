---
id: benchmark-member-crawl-scope
version: 1
title: Crawl-Umfang für Benchmark-Mitglieder konfigurieren
locale: de
visibility: authenticated
contexts:
  - benchmarks
intents:
  - Crawl-Umfang für Mitglied festlegen
  - Pfadpräfix-Override für Benchmark
  - Fakultäts-Crawl eingrenzen
  - Benchmark-Pfadfilter
keywords:
  - Crawl-Umfang
  - Pfadpräfixe
  - Fakultätspfad
  - erlaubte Hosts
  - Vergleichsbasis
  - Mitgliederisolierung
suggested_prompts:
  - "Warum sollte ich den Crawl-Umfang eines Mitglieds auf einen Fakultätspfad beschränken?"
  - "Wie lege ich Pfadpräfixe für ein Benchmark-Mitglied fest?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-member-settings
  - benchmark-member-limits
  - trigger-benchmark-analysis
last_reviewed: 2026-09-05
---

## Short answer

Die Konfiguration des Crawl-Umfangs beschränkt die Analyse gezielt auf spezifische Fakultäts- oder Institutsverzeichnisse (beispielsweise auf Informatik-Teilbereiche). Dies gewährleistet faire, fachbereichsspezifische Vergleiche, ohne fachfremde Hochschulseiten, Mensapläne, Sportangebote oder zentrale Verwaltungsbereiche mitzuerfassen.

## Steps

1. Öffnen Sie die Cluster-Einstellungen Ihres Benchmarks über das Einstellungsmenü.
2. Klicken Sie bei der gewünschten Hochschule auf den Button Mitgliedskonfiguration bearbeiten.
3. Tragen Sie unter Einzuschließende Pfadpräfixe die spezifischen Teilpfade ein (z. B. für Informatik oder Studienangebote).
4. Definieren Sie unter Auszuschließende Pfadpräfixe Verzeichnisse wie News-Archive, Terminkalender oder Intranetbereiche.
5. Speichern Sie die Konfiguration ab, um den angepassten Erfassungsbereich für künftige Cluster-Läufe zu aktivieren.

## What happens next?

Bei der nächsten Benchmark-Analyse erfasst der Crawler ausschließlich URLs, die mit den definierten Pfadpräfixen beginnen. Die berechneten Scores spiegeln somit exakt die inhaltliche Qualität des gewünschten Studienangebots wider.

## Important notes

- Große Hochschulen vereinen hunderte Studiengänge unter einer Hauptdomain; Pfadfilter isolieren das gewünschte Studienfeld zuverlässig.
- Pfadpräfixe werden mit führendem Schrägstrich angegeben, beispielsweise für Fachbereiche oder Institute.
- Im Benchmark eingestellte Pfadfilter überschreiben nicht die standardmäßige Hauptkonfiguration des Projekts.
- Sinnvolle Pfadgrenzen verhindern, dass irrelevante Universitätsseiten das Kriterienurteil verwässern.
