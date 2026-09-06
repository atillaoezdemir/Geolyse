---
id: benchmark-member-settings
version: 1
title: Mitgliedereinstellungen und Overrides im Benchmark
locale: de
visibility: authenticated
contexts:
  - benchmarks
intents:
  - Benchmark-Mitgliedereinstellungen konfigurieren
  - Cluster-Mitglieder Overrides
  - Crawl-Parameter für Mitglied anpassen
  - Mitgliederumfang einstellen
keywords:
  - Mitgliedereinstellungen
  - Cluster-Overrides
  - Crawl-Umfang
  - URL-Limits
  - isolierte Konfiguration
  - Mitgliedschaft
suggested_prompts:
  - "Verändern Mitgliedereinstellungen im Benchmark die Haupteinstellungen des Projekts?"
  - "Welche Parameter können für ein Mitglied überschrieben werden?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-member-crawl-scope
  - benchmark-member-limits
  - add-project-to-benchmark
last_reviewed: 2026-09-05
---

## Short answer

Mitgliedereinstellungen im Benchmark ermöglichen clusterspezifische Crawl-Pfade, Filter und Grenzwerte für jede Mitgliedshochschule. Diese Overrides gelten ausschließlich bei Benchmark-Analysen und verändern das Hauptprojekt nicht.

## Steps

1. Öffnen Sie den Benchmark-Cluster und wechseln Sie in die Cluster-Einstellungen.
2. Suchen Sie die gewünschte Hochschule und klicken Sie auf Mitgliedskonfiguration bearbeiten.
3. Passen Sie Pfade und Limits an: Website-URL, erlaubte Hosts, Pfadpräfixe sowie maximale URL- und PDF-Zahlen.
4. Klicken Sie auf Konfiguration speichern, um die clusterspezifischen Overrides zu sichern.

## What happens next?

Bei Ausführung einer Benchmark-Analyse beachtet der Crawler exakt diese Grenzwerte, wodurch ein präziser und fairer Vergleich zwischen den Fachbereichen der teilnehmenden Hochschulen gewährleistet wird.

## Important notes

- Overrides werden in der Mitgliedschaftsrelation gespeichert und berühren die globalen Projektdaten nicht.
- Eine Universität kann in einem Cluster auf Informatik und in einem anderen auf Maschinenbau eingegrenzt werden.
- Zu den einstellbaren Overrides gehören Start-URL, erlaubte Hosts, Pfadfilter, maximale URL-Anzahl, Tiefe und PDF-Limits.
