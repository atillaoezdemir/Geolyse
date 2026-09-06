---
id: ai-pipeline-overview
version: 1
title: Übersicht über die KI-Pipeline-Administration
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - ki-pipeline verwalten
  - pipeline-stufen anzeigen
  - llm-auswertung konfigurieren
  - ki-pipeline prüfen
keywords:
  - pipeline
  - stufen
  - llm
  - auswertung
  - admin
  - konfiguration
suggested_prompts:
  - "Wie funktioniert die KI-Pipeline-Administration?"
  - "Wo sehe ich alle Auswertungsstufen der KI-Pipeline?"
actions:
  - open_ai_pipeline_admin
  - open_dashboard
related_articles:
  - ai-pipeline-prompts
  - ai-pipeline-steps
  - analysis-limits
last_reviewed: 2026-09-05
---

## Short answer
Die KI-Pipeline-Administration bietet die zentrale Steuerung über automatisierte Audit-Stufen, LLM-Prompt-Vorlagen, Kriterienzuordnungen und globale Ausführungsgrenzen. Administratoren überwachen hier den Durchsatz der Worker und kalibrieren die Analyse von Webseiten und akademischen PDFs.

## Steps
1. Öffnen Sie das linke Navigationsmenü und wählen Sie KI-Pipeline-Admin aus.
2. Prüfen Sie die obere Statuskarte mit der Kapazität des Prefect-Worker-Pools und dem aktuellen Auftragsdurchsatz.
3. Wechseln Sie zwischen den Reitern Stufen, Prompts und Grenzwerte, um die Konfiguration einzusehen.
4. Kontrollieren Sie, ob jede aktive Auswertungsstufe korrekt mit den vorgesehenen LLM-Modellen verknüpft ist.
5. Klicken Sie auf Konfiguration speichern, wenn Sie globale Einstellungen anpassen.

## What happens next?
Aktualisierte Einstellungen werden umgehend im administrativen Speicher abgelegt. Künftige Pipeline-Läufe greifen bei der Ausführung aller anstehenden Projektaudits automatisch auf diese neuen Vorgaben zu.

## Important notes
Änderungen an Pipeline-Parametern verändern niemals bereits abgeschlossene historische Audit-Läufe. Frühere Projektbewertungen bleiben unveränderlich. Da GEOlyse ein Single-Admin-Sicherheitsmodell nutzt, wirken sich Änderungen in dieser Konsole unmittelbar auf das gesamte System aus.
