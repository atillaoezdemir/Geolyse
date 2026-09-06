---
id: project-settings
version: 1
title: Projekteinstellungen konfigurieren
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - projekteinstellungen konfigurieren
  - projektparameter bearbeiten
  - crawl limits und scope anpassen
  - projektkonfiguration verwalten
keywords:
  - projekteinstellungen
  - konfiguration
  - crawl-limits
  - umfangsregeln
  - erlaubte hosts
  - lebenszyklus-einstellungen
suggested_prompts:
  - "Wo kann ich Crawl-Limits und Pfadregeln für ein Projekt anpassen?"
  - "Wie konfiguriere ich Projekteinstellungen in GEOlyse?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - project-identity
  - crawl-limits
last_reviewed: 2026-09-05
---

## Short answer

In den Projekteinstellungen verwalten Administratoren die Identität des Projekts, URL-Filter, Crawl-Tiefen, Höchstgrenzen für Seiten sowie alle Lebenszyklus-Aktionen.

## Steps

1. Wählen Sie das gewünschte Projekt aus dem **Projektkatalog** aus.
2. Klicken Sie in der oberen Projekt-Navigationsleiste auf den Reiter **Einstellungen**.
3. Navigieren Sie durch die Abschnitte **Allgemeine Identität**, **Crawl-Umfang** und **Lebenszyklus**.
4. Passen Sie Werte wie erlaubte Hostnamen, einzuschließende Pfad-Präfixe oder Seitenlimits flexibel an.
5. Prüfen Sie bei Bedarf die Optionen im Gefahrenbereich zur Archivierung oder endgültigen Löschung.
6. Klicken Sie am Ende des Formulars auf **Änderungen speichern**, um die Einstellungen dauerhaft zu sichern.

## What happens next?

Die Änderungen greifen unmittelbar für alle zukünftigen Analyse-Läufe. Historische Audits, archivierte Berichte und frühere Scores bleiben zur lückenlosen Nachvollziehbarkeit und für Benchmark-Vergleiche unverändert erhalten.

## Important notes

- Anpassungen am Crawl-Umfang steuern gezielt, welche Unterseiten beim nächsten Durchlauf erfasst werden.
- Das Ausschließen von Pfaden oder das Verringern von Seitenlimits löscht niemals bestehende Projektdaten oder historische Berichte.
- Im Single-Admin-Modell von GEOlyse sind Änderungen an den Einstellungen dem authentifizierten Administrator vorbehalten.
