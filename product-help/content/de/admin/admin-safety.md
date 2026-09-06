---
id: admin-safety
version: 1
title: Administrative Sicherheitsgrenzen und Betriebsrichtlinien
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - admin-sicherheitsregeln
  - unveränderliche logs
  - vorsicht bei prompt-änderung
  - administrative sicherheitsgrenzen
keywords:
  - admin-sicherheit
  - sicherheit
  - unveränderliche logs
  - single-admin
  - betriebsgrenzen
suggested_prompts:
  - "Welche Sicherheitsrichtlinien gelten für Administratoren?"
  - "Beeinflussen Prompt-Änderungen vergangene Audit-Ergebnisse?"
actions:
  - open_ai_pipeline_admin
  - open_account
related_articles:
  - ai-pipeline-prompts
  - analysis-limits
  - permission-problem
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse folgt strengen betrieblichen Sicherheitsgrenzen: Anpassungen an Pipeline-Prompts wirken sich ausschließlich auf künftige Analysen aus, historische Verlaufsprotokolle sind dauerhaft unveränderlich und der administrative Zugang unterliegt einem Single-Admin-Modell ohne Mandantentrennung.

## Steps
1. Testen Sie geplante Änderungen an Prompt-Vorlagen vorab gründlich in der Site-Fetch-Sandbox mit Testdokumenten.
2. Überprüfen Sie Grenzwerte und Worker-Kapazitäten, bevor Sie globale Nebenläufigkeitsregeln oder Timeouts modifizieren.
3. Verwalten Sie das Administratorpasswort sicher über einen zentralen Passwort-Manager Ihres Vertrauens.
4. Kontrollieren Sie regelmäßig die Systemprotokolle, Statusindikatoren und Fehlermeldungen im Analyse-Verlauf.
5. Melden Sie sich nach Abschluss aller administrativen Arbeiten stets ab, um aktive JWT-Sitzungstoken sofort serverseitig zu entwerten.

## What happens next?
Die Plattform sichert alle operativen Sicherheitsgrenzen direkt auf API-Ebene ab. Bereits abgeschlossene Audits, berechnete GEO-Score-Verläufe, Empfehlungen und formale Berichte können nachträglich von niemandem manipuliert oder überschrieben werden.

## Important notes
GEOlyse arbeitet mit einem strikten Single-Admin-Modell ohne mandantenfähige Team-Rollen oder Nutzergruppen. Alle vorgenommenen Einstellungen gelten unmittelbar übergreifend für alle Projekte im System. Teilen Sie administrative Zugangsdaten niemals mit Unbefugten.
