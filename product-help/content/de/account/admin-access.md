---
id: admin-access
version: 1
title: Single-Admin-Architektur und geschützte Bereiche
locale: de
visibility: authenticated
contexts:
  - global
  - account
  - admin
intents:
  - das single admin modell verstehen
  - geschuetzte administrative bereiche in geolyse
  - warum keine mandanten oder rollen existieren
  - zugriff auf administrative systemsteuerungen
keywords:
  - admin zugang
  - single admin
  - rollen
  - berechtigungen
  - geschuetzte routen
  - systemadmin
suggested_prompts:
  - "Wie funktioniert das Single-Admin-Modell in GEOlyse?"
  - "Welche geschuetzten administrativen Bereiche gibt es in der Plattform?"
actions:
  - open_account
  - open_ai_pipeline_admin
related_articles:
  - account-profile
  - account-security
  - platform-navigation
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse basiert auf einer schlanken Single-Admin-Architektur, bei der ein zentraler Administrator die uneingeschränkte Steuerungs- und Diagnosekontrolle ohne den Overhead von Mandantenrollen ausübt.

## Steps

1. Melden Sie sich mit den Hauptadministrator-Zugangsdaten an, um alle Plattformmodule und geschützten Steuerungsbereiche freizuschalten.
2. Steuern Sie den gesamten Projektlebenszyklus: Neue Domains anlegen, Crawl-Tiefen festlegen, Analysen anstoßen und PDF-Prüfberichte generieren.
3. Öffnen Sie den Bereich KI-Pipeline-Administration, um Prompt-Vorlagen für LLM-Prüfungen, Kriterienzuordnungen und Pipeline-Phasen einzusehen.
4. Nutzen Sie den Bereich Site-Fetch-Admin zur gezielten Fehlerdiagnose und Durchführung manueller KI-Evaluierungen auf isolierten Webseiten.
5. Verwalten Sie Aufbewahrungsfristen für Analysedaten, bereinigen Sie Chat-Verläufe und konfigurieren Sie vergleichende Benchmark-Cluster.

## What happens next?

Sämtliche Konfigurationen, Audits und Berichtsexporte werden verbindlich unter den Rechten des angemeldeten Systemadministrators ausgeführt.

## Important notes

- GEOlyse verzichtet bewusst auf Multi-Tenant-Teams, Einladungslinks und mehrstufige Rollenkonzepte (RBAC) zur Reduzierung von Komplexität.
- Dieser geradlinige Aufbau minimiert administrative Fehler und verhindert versehentliche Datenüberschneidungen zuverlässig.
- Server-Umgebungsvariablen, Datenbankverbindungen und KI-API-Schlüssel bleiben auf Betriebssystemebene geschützt und sind nicht über die Oberfläche editierbar.
