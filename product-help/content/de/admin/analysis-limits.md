---
id: analysis-limits
version: 1
title: Konfiguration globaler Analyse-Grenzwerte und Nebenläufigkeit
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - analyse-grenzwerte konfigurieren
  - crawler-nebenläufigkeit festlegen
  - worker-limits verwalten
  - ratenbegrenzung einstellen
keywords:
  - analyse-grenzwerte
  - nebenläufigkeit
  - worker-pool
  - ratenbegrenzung
  - crawler-timeout
suggested_prompts:
  - "Wo konfiguriere ich Crawler-Nebenläufigkeit und Timeouts?"
  - "Wie verhindere ich eine Überlastung externer Server durch Worker?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-overview
  - slow-analysis
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Die administrativen Analyse-Grenzwerte steuern parallele Crawler-Verbindungen, Anfrageraten pro Host-Domain, Standard-Crawltiefen, Timeouts und LLM-Batch-Größen für die gesamte GEOlyse-Installation.

## Steps
1. Öffnen Sie die Konsole von KI-Pipeline-Admin und wechseln Sie zum Reiter Grenzwerte.
2. Passen Sie die Anzahl paralleler Crawler-Worker an, um gleichzeitige HTTP-Verbindungen wirksam zu deckeln.
3. Konfigurieren Sie die Domain-Verzögerung (in Millisekunden), um Zielserver nicht zu überlasten und Ratenbegrenzungen zu vermeiden.
4. Legen Sie verbindliche Timeouts für Verbindungsabbrüche bei nicht reagierenden externen Webseiten fest.
5. Bestimmen Sie die maximale Dateigröße für herunterzuladende PDF-Dokumente, um Speicherengpässe zu verhindern.
6. Klicken Sie auf Grenzwerte speichern, um die Richtlinien für alle Hintergrund-Worker zu aktivieren.

## What happens next?
Die Prefect-Orchestrierung und die Worker-Pools wenden die neuen Beschränkungen sofort auf alle laufenden und anstehenden Audit-Aufträge an. Dadurch wird ein stabiles, richtlinienkonformes Crawling ohne Serverüberlastung gewährleistet.

## Important notes
Geringere Nebenläufigkeit und längere Pausenintervalle verhindern zuverlässig HTTP-429-Blockaden durch Hochschulserver, verlängern jedoch die Gesamtlaufzeit der Audits. Höhere Werte setzen ausreichende Server-Ressourcen und eine stabile Netzwerkbandbreite voraus.
