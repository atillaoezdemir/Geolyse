---
id: create-benchmark-cluster
version: 1
title: Benchmark-Cluster erstellen
locale: de
visibility: authenticated
contexts:
  - benchmarks
intents:
  - neuen Benchmark-Cluster anlegen
  - vergleichenden Benchmark starten
  - Benchmark-Gruppe einrichten
  - Cluster erstellen
keywords:
  - Benchmark erstellen
  - neuer Cluster
  - Fachdisziplin
  - Vorlagenauswahl
  - eigener Cluster
  - Cluster-Einrichtung
suggested_prompts:
  - "Wie erstelle ich einen neuen Benchmark-Cluster?"
  - "Kann ich beim Erstellen eine Vorlage verwenden?"
actions:
  - open_create_benchmark
  - open_benchmarks
related_articles:
  - benchmark-presets
  - custom-benchmark
  - add-project-to-benchmark
last_reviewed: 2026-09-05
---

## Short answer

Sie erstellen einen Benchmark-Cluster über die Schaltfläche 'Benchmark erstellen' in der Benchmark-Übersicht. Dabei können Sie zwischen bewährten Vorlagen (Presets) oder einer individuellen Konfiguration mit frei gewählten Mitgliedern wählen.

## Steps

1. Wechseln Sie zu Benchmarks und klicken Sie oben rechts auf Benchmark erstellen.
2. Wählen Sie den gewünschten Modus: Vorlage verwenden (Preset) oder Individuellen Benchmark anlegen.
3. Geben Sie einen aussagekräftigen Namen sowie eine Beschreibung für den Vergleichszweck ein.
4. Wählen Sie die Fachdisziplin (z. B. Informatik, Wirtschaftsinformatik oder Ingenieurwissenschaften).
5. Klicken Sie auf Speichern und fortfahren, um den Cluster anzulegen und zur Mitgliederverwaltung zu gelangen.

## What happens next?

Der Cluster wird in der Datenbank angelegt. Bei Wahl einer Vorlage werden die Hochschulen samt Pfadpräfixen automatisch vorbefüllt. Bei einem eigenen Cluster können Sie nun Ihre gewünschten Projekte zuweisen.

## Important notes

- Vorlagen enthalten bereits geprüfte URL-Pfade für bayerische Hochschulen und technische Universitäten.
- Die Erstellung erfordert lediglich eine normale Anmeldung im Single-Admin-System von GEOlyse.
- Name, Beschreibung und Disziplin können später jederzeit in den Einstellungen angepasst werden.
