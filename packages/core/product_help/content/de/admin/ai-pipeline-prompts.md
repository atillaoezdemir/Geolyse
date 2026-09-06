---
id: ai-pipeline-prompts
version: 1
title: Verwalten von Prompt-Vorlagen der KI-Pipeline
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - llm-prompts bearbeiten
  - auswertungs-prompts ändern
  - prompt-vorlagen aktualisieren
  - kriterien-prompts verwalten
keywords:
  - prompts
  - llm-vorlagen
  - kriterienauswertung
  - bewertungs-prompts
  - system-prompt
suggested_prompts:
  - "Wie bearbeite ich Prompt-Vorlagen der Pipeline?"
  - "Welche Prompts bewerten die sechs kanonischen Kriterien?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-overview
  - content-types-and-criteria
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Die Prompt-Verwaltung der KI-Pipeline ermöglicht Administratoren das Einsehen und Anpassen von System- und Benutzer-Prompts, die von Sprachmodellen zur Inhaltsevaluation genutzt werden. Diese Vorlagen steuern die Benotung der kanonischen Kriterien wie Coverage, Evidence und Authority.

## Steps
1. Rufen Sie KI-Pipeline-Admin auf und wechseln Sie zum Reiter Prompts.
2. Wählen Sie die Auswertungsstufe und das gewünschte kanonische Kriterium aus.
3. Überprüfen Sie im Vorlageneditor die Platzhalter für Markdown-Inhalte, Überschriften und Metadaten.
4. Passen Sie Auswertungsregeln, Notenstufen oder Kriterienleitfäden vorsichtig an.
5. Testen Sie den geänderten Prompt vor dem Speichern mit einem Beispieltext in der Test-Seitenleiste.
6. Klicken Sie auf Prompt speichern, um die Aktualisierung anzuwenden.

## What happens next?
Zukünftige Pipeline-Läufe verwenden sofort die überarbeiteten Prompt-Vorlagen. Die Auswertungs-Worker übermitteln den zusammengestellten Text an das LLM und parsen die strukturierte Antwort in Kriteriennoten.

## Important notes
Prompt-Änderungen beeinflussen die künftige Notenverteilung direkt. Behalten Sie das geforderte JSON-Ausgabeformat zwingend bei, damit nachgelagerte Synthese-Flows Noten und Zitate fehlerfrei verarbeiten können. Frühere Auswertungen bleiben unverändert.
