"""Data definitions for the 11 Admin product help topics in English and German."""
from __future__ import annotations

ADMIN_ARTICLES = [
    # 1. ai-pipeline-overview
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "ai-pipeline-overview",
                "version": 1,
                "title": "AI Pipeline Administration Overview",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "manage ai pipeline",
                    "view pipeline stages",
                    "configure llm evaluation",
                    "inspect ai pipeline",
                ],
                "keywords": [
                    "pipeline",
                    "stages",
                    "llm",
                    "evaluation",
                    "admin",
                    "configuration",
                ],
                "suggested_prompts": [
                    "How does the AI pipeline administration work?",
                    "Where can I see all AI pipeline evaluation stages?",
                ],
                "actions": ["open_ai_pipeline_admin", "open_dashboard"],
                "related_articles": [
                    "ai-pipeline-prompts",
                    "ai-pipeline-steps",
                    "analysis-limits",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
The AI Pipeline Administration center provides centralized governance over automated audit stages, LLM prompt templates, canonical criteria mappings, and execution limits. Administrators use this interface to inspect worker throughput and calibrate how GEOlyse analyzes web pages and academic PDFs.

## Steps
1. Open the left navigation menu and select AI Pipeline Admin.
2. Review the top status summary card displaying active Prefect worker pool capacity and current job throughput.
3. Switch between the Stages, Prompts, and Limits tabs to review your current configuration parameters.
4. Verify that each active stage connects to the designated evaluation models and parser services.
5. Click Save Configuration if you make any adjustments to global pipeline properties.

## What happens next?
Updated configurations are stored immediately in the administrative settings store. Newly scheduled pipeline runs pull these active configurations when executing analysis tasks across all monitored projects.

## Important notes
Modifying pipeline parameters never alters completed historical audit runs. Past project scores remain completely immutable. Furthermore, because GEOlyse operates on a single-admin authentication model, any changes made in this admin console apply globally to all subsequent pipeline executions across the platform.""",
        },
        "de": {
            "metadata": {
                "id": "ai-pipeline-overview",
                "version": 1,
                "title": "Übersicht über die KI-Pipeline-Administration",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "ki-pipeline verwalten",
                    "pipeline-stufen anzeigen",
                    "llm-auswertung konfigurieren",
                    "ki-pipeline prüfen",
                ],
                "keywords": [
                    "pipeline",
                    "stufen",
                    "llm",
                    "auswertung",
                    "admin",
                    "konfiguration",
                ],
                "suggested_prompts": [
                    "Wie funktioniert die KI-Pipeline-Administration?",
                    "Wo sehe ich alle Auswertungsstufen der KI-Pipeline?",
                ],
                "actions": ["open_ai_pipeline_admin", "open_dashboard"],
                "related_articles": [
                    "ai-pipeline-prompts",
                    "ai-pipeline-steps",
                    "analysis-limits",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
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
Änderungen an Pipeline-Parametern verändern niemals bereits abgeschlossene historische Audit-Läufe. Frühere Projektbewertungen bleiben unveränderlich. Da GEOlyse ein Single-Admin-Sicherheitsmodell nutzt, wirken sich Änderungen in dieser Konsole unmittelbar auf das gesamte System aus.""",
        },
    },
    # 2. ai-pipeline-prompts
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "ai-pipeline-prompts",
                "version": 1,
                "title": "Managing AI Pipeline Prompt Templates",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "edit llm prompts",
                    "change evaluation prompts",
                    "update ai prompt template",
                    "manage criteria prompts",
                ],
                "keywords": [
                    "prompts",
                    "llm templates",
                    "criteria evaluation",
                    "scoring prompts",
                    "system prompt",
                ],
                "suggested_prompts": [
                    "How do I edit pipeline prompt templates?",
                    "Which prompts evaluate the six canonical criteria?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-overview",
                    "content-types-and-criteria",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
The AI Pipeline Prompts manager allows platform administrators to inspect and refine system and user prompt templates used by language models during content evaluation. These prompts guide how models score content against canonical criteria like Coverage, Evidence, and Authority.

## Steps
1. Navigate to AI Pipeline Admin and select the Prompts tab.
2. Select the evaluation stage and choose the target criterion you wish to examine.
3. Review the prompt template editor containing variable placeholders such as document markdown, headings, and metadata.
4. Modify evaluation instructions, scoring bands, or rubric guidelines as needed.
5. Test the updated prompt against sample text using the test drawer before saving.
6. Click Save Prompt to deploy the updated template.

## What happens next?
Future pipeline runs use the updated prompt template when evaluating extracted content. The evaluation worker transmits the rendered prompt to the LLM and parses the structured response into criteria scores.

## Important notes
Prompt adjustments directly impact future scoring distributions. Always preserve required JSON output schemas in your prompt instructions so downstream synthesis flows can parse scores and evidence quotes correctly. Historical evaluations are never updated retroactively.""",
        },
        "de": {
            "metadata": {
                "id": "ai-pipeline-prompts",
                "version": 1,
                "title": "Verwalten von Prompt-Vorlagen der KI-Pipeline",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "llm-prompts bearbeiten",
                    "auswertungs-prompts ändern",
                    "prompt-vorlagen aktualisieren",
                    "kriterien-prompts verwalten",
                ],
                "keywords": [
                    "prompts",
                    "llm-vorlagen",
                    "kriterienauswertung",
                    "bewertungs-prompts",
                    "system-prompt",
                ],
                "suggested_prompts": [
                    "Wie bearbeite ich Prompt-Vorlagen der Pipeline?",
                    "Welche Prompts bewerten die sechs kanonischen Kriterien?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-overview",
                    "content-types-and-criteria",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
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
Prompt-Änderungen beeinflussen die künftige Notenverteilung direkt. Behalten Sie das geforderte JSON-Ausgabeformat zwingend bei, damit nachgelagerte Synthese-Flows Noten und Zitate fehlerfrei verarbeiten können. Frühere Auswertungen bleiben unverändert.""",
        },
    },
    # 3. ai-pipeline-steps
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "ai-pipeline-steps",
                "version": 1,
                "title": "Configuring AI Pipeline Steps and Execution Stages",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "configure pipeline steps",
                    "view pipeline stages",
                    "manage analysis workflow",
                    "inspect evaluation stages",
                ],
                "keywords": [
                    "pipeline steps",
                    "stages",
                    "discovery",
                    "extraction",
                    "ocr",
                    "synthesis",
                ],
                "suggested_prompts": [
                    "What steps make up the GEOlyse analysis pipeline?",
                    "How are evaluation stages configured?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-overview",
                    "enable-or-disable-pipeline-step",
                    "force-ai-evaluation",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
The GEOlyse analysis pipeline processes web assets across five sequential stages: Discovery, Content Extraction, PDF Processing & OCR, LLM Evaluation, and Synthesis. The Steps view details execution settings, timeouts, and batch sizes for each stage.

## Steps
1. Open AI Pipeline Admin from the main menu.
2. Click on the Steps tab to inspect the five sequential pipeline stages.
3. Review the Discovery settings controlling sitemap crawling and internal link extraction.
4. Examine Content Extraction parameters for HTML boilerplate removal and markdown conversion.
5. Check PDF Processing and OCR fallback rules for academic documents.
6. Inspect batch limits for LLM Evaluation and weight formulas in the Synthesis stage.

## What happens next?
When an analysis is initiated from Project History or via Copilot, Prefect orchestrates the task flow through these configured steps. Each step persists its intermediate output to the database before advancing to the next.

## Important notes
Each stage depends on the successful output of preceding steps. For example, LLM Evaluation requires structured markdown text generated by Content Extraction or PDF Processing. Modifying core step order is restricted to maintain platform data contracts.""",
        },
        "de": {
            "metadata": {
                "id": "ai-pipeline-steps",
                "version": 1,
                "title": "Konfiguration von Schritten und Ausführungsphasen der KI-Pipeline",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "pipeline-schritte konfigurieren",
                    "pipeline-phasen anzeigen",
                    "analyse-workflow verwalten",
                    "auswertungsstufen prüfen",
                ],
                "keywords": [
                    "pipeline-schritte",
                    "stufen",
                    "discovery",
                    "extraktion",
                    "ocr",
                    "synthese",
                ],
                "suggested_prompts": [
                    "Aus welchen Schritten besteht die GEOlyse-Analyse-Pipeline?",
                    "Wie werden Auswertungsstufen konfiguriert?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-overview",
                    "enable-or-disable-pipeline-step",
                    "force-ai-evaluation",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Die GEOlyse-Analyse-Pipeline verarbeitet Web-Inhalte in fünf aufeinanderfolgenden Phasen: Discovery, Content-Extraktion, PDF-Verarbeitung & OCR, LLM-Evaluation und Synthese. Die Schritte-Ansicht zeigt Ausführungsoptionen, Timeouts und Batch-Größen jeder Phase.

## Steps
1. Öffnen Sie KI-Pipeline-Admin über das Hauptmenü.
2. Wechseln Sie zum Reiter Stufen, um die fünf Pipeline-Phasen einzusehen.
3. Kontrollieren Sie die Discovery-Einstellungen für Sitemap-Crawling und Link-Erkennung.
4. Überprüfen Sie die HTML-Extraktionsparameter für Boilerplate-Bereinigung und Markdown-Erzeugung.
5. Prüfen Sie die PDF-Verarbeitung und OCR-Rückfallregeln für akademische Dokumente.
6. Kontrollieren Sie Batch-Grenzen der LLM-Evaluation sowie die Gewichtung der abschließenden Synthese.

## What happens next?
Wird eine Analyse im Projektverlauf oder per Copilot gestartet, steuert Prefect den Ablauf durch diese Stufen. Jeder Schritt speichert Zwischenergebnisse in der Datenbank, bevor die nächste Phase beginnt.

## Important notes
Jede Stufe baut auf den Ergebnissen der vorherigen Stufe auf. Die LLM-Evaluation setzt beispielsweise sauberes Markdown aus der Extraktion voraus. Die Kernreihenfolge der Stufen ist fixiert, um Datenintegrität zu garantieren.""",
        },
    },
    # 4. content-types-and-criteria
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "content-types-and-criteria",
                "version": 1,
                "title": "Mapping Content Types to Evaluation Criteria",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "map criteria to content",
                    "content types evaluation",
                    "configure scoring criteria",
                    "academic pdf criteria",
                ],
                "keywords": [
                    "content types",
                    "criteria",
                    "html pages",
                    "academic pdfs",
                    "coverage",
                    "authority",
                ],
                "suggested_prompts": [
                    "How are criteria mapped to different content types?",
                    "Which criteria apply to academic PDFs versus web pages?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-prompts",
                    "manual-page-evaluation",
                    "pdf-processing-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse evaluates both HTML web pages and academic PDF documents using the six canonical criteria: Coverage, Evidence, Coherence, Clarity, Authority, and Citation. This administrative view configures rubric mappings and criteria weightings specific to each document format.

## Steps
1. Navigate to AI Pipeline Admin and choose the Content Types & Criteria section.
2. Select the target document type: HTML Web Pages or Academic PDFs.
3. Review the active criteria matrix showing which evaluators run for that content type.
4. Inspect weight assignments for each criterion (for instance, emphasizing Citation and Authority for research publications).
5. Adjust threshold scores that trigger low-score recommendations in project reports.
6. Click Save Criteria Mapping to apply your adjustments.

## What happens next?
During stage 4 evaluation, documents are routed to rubrics configured for their specific content type. The resulting criteria scores (0 to 100) are aggregated into the overall GEO score according to these weights.

## Important notes
Web pages emphasize direct answer Coverage and structural Clarity, whereas academic PDFs receive deeper checks on institutional Authority and verifiable Citations. All criteria conform strictly to the canonical six-criteria standard across the platform.""",
        },
        "de": {
            "metadata": {
                "id": "content-types-and-criteria",
                "version": 1,
                "title": "Zuordnung von Inhaltstypen zu Bewertungskriterien",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "kriterien inhaltstypen zuordnen",
                    "inhaltstypen bewertung",
                    "bewertungskriterien konfigurieren",
                    "kriterien akademische pdfs",
                ],
                "keywords": [
                    "inhaltstypen",
                    "kriterien",
                    "html-seiten",
                    "akademische pdfs",
                    "coverage",
                    "authority",
                ],
                "suggested_prompts": [
                    "Wie werden Kriterien verschiedenen Inhaltstypen zugeordnet?",
                    "Welche Kriterien gelten für akademische PDFs im Vergleich zu Webseiten?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-prompts",
                    "manual-page-evaluation",
                    "pdf-processing-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse bewertet HTML-Webseiten und akademische PDF-Dokumente anhand der sechs kanonischen Kriterien: Coverage, Evidence, Coherence, Clarity, Authority und Citation. Dieser Administrationsbereich regelt die formatspezifischen Rubriken und Kriteriengewichtungen.

## Steps
1. Rufen Sie KI-Pipeline-Admin auf und öffnen Sie den Bereich Inhaltstypen & Kriterien.
2. Wählen Sie das gewünschte Dokumentenformat: HTML-Webseiten oder Akademische PDFs.
3. Überprüfen Sie die aktive Kriterienmatrix für den ausgewählten Inhaltstyp.
4. Prüfen Sie die Kriteriengewichtung (z. B. stärkere Betonung von Citation und Authority bei Studienplänen).
5. Passen Sie Schwellenwerte an, die Handlungsempfehlungen für niedrige Teilnoten auslösen.
6. Klicken Sie auf Kriterienzuordnung speichern.

## What happens next?
In Stufe 4 der Pipeline werden Dokumente anhand der formatspezifischen Rubrik analysiert. Die ermittelten Kriterienwerte (0 bis 100) fließen gewichtet in den übergeordneten GEO-Gesamtwert ein.

## Important notes
Webseiten fokussieren Direktheits-Coverage und hierarchische Klarheit, während Forschungs-PDFs vor allem auf institutionelle Autorität und Zitate geprüft werden. Alle Bewertungen stützen sich ausnahmslos auf die sechs kanonischen Kriterien.""",
        },
    },
    # 5. enable-or-disable-pipeline-step
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "enable-or-disable-pipeline-step",
                "version": 1,
                "title": "Enabling or Disabling Pipeline Evaluation Steps",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "disable pipeline step",
                    "toggle evaluation step",
                    "turn off pdf ocr",
                    "enable analysis stage",
                ],
                "keywords": [
                    "pipeline step",
                    "toggle",
                    "disable step",
                    "enable step",
                    "ocr toggle",
                    "modular stage",
                ],
                "suggested_prompts": [
                    "Can I disable OCR or deep PDF extraction in the pipeline?",
                    "How do I toggle optional evaluation steps?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-steps",
                    "ai-pipeline-overview",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Platform administrators can toggle optional pipeline steps—such as resource-intensive PDF optical character recognition (OCR) or supplemental keyword heuristics—to balance analysis speed against evaluation depth.

## Steps
1. Access AI Pipeline Admin and navigate to the Steps tab.
2. Locate the modular pipeline steps equipped with an Enable/Disable toggle switch.
3. Identify the step you wish to toggle, such as PDF OCR Fallback or Keyword Extraction.
4. Click the toggle switch to change the state between Enabled and Disabled.
5. Review the operational confirmation modal noting the impact on analysis duration and score granularity.
6. Confirm the change to update the active pipeline definition.

## What happens next?
Subsequent pipeline executions skip disabled steps. In run logs and stage monitors, skipped steps are tagged with a Skipped badge rather than Failed, and the flow proceeds immediately to the next task.

## Important notes
Mandatory core stages—Discovery, Content Extraction, LLM Evaluation, and Synthesis—cannot be disabled because omitting them prevents GEO score calculation. Disabling OCR means scanned image-only PDFs will yield empty text and cannot be evaluated by the LLM.""",
        },
        "de": {
            "metadata": {
                "id": "enable-or-disable-pipeline-step",
                "version": 1,
                "title": "Aktivieren oder Deaktivieren von Schritten der Auswertungspipeline",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "pipeline-schritt deaktivieren",
                    "auswertungsstufe umschalten",
                    "pdf-ocr ausschalten",
                    "analysephase aktivieren",
                ],
                "keywords": [
                    "pipeline-schritt",
                    "umschalten",
                    "schritt deaktivieren",
                    "schritt aktivieren",
                    "ocr umschalten",
                    "modulare stufe",
                ],
                "suggested_prompts": [
                    "Kann ich OCR oder tiefgehende PDF-Extraktion in der Pipeline deaktivieren?",
                    "Wie schalte ich optionale Auswertungsschritte um?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-steps",
                    "ai-pipeline-overview",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Administratoren können optionale Schritte der Analyse-Pipeline—wie rechenintensive PDF-Texterkennung (OCR) oder ergänzende Keyword-Heuristiken—gezielt ein- oder ausschalten. Auf diese Weise lässt sich ein optimaler Ausgleich zwischen Ausführungsgeschwindigkeit und Analysetiefe erzielen.

## Steps
1. Öffnen Sie die KI-Pipeline-Administration über das linke Hauptmenü und wechseln Sie zum Reiter Stufen.
2. Suchen Sie nach den modularen Pipeline-Schritten, die mit einem interaktiven Schiebeschalter versehen sind.
3. Wählen Sie den gewünschten Teilschritt aus, beispielsweise die PDF-OCR-Rückfallebene oder die Keyword-Dichte-Extraktion.
4. Klicken Sie auf den Schalter, um den Status zwischen Aktiviert und Deaktiviert zu wechseln.
5. Lesen Sie den Hinweisdialog über die Auswirkungen auf Gesamtlaufzeit und Kriteriendurchdringung aufmerksam durch.
6. Bestätigen Sie den Vorgang, um die geänderte Pipeline-Konfiguration dauerhaft im System zu hinterlegen.

## What happens next?
Alle künftigen Pipeline-Läufe überspringen deaktivierte Schritte automatisch. In den detaillierten Ausführungsprotokollen werden diese Stufen mit dem Status Übersprungen markiert, woraufhin die Pipeline unterbrechungsfrei mit der nächsten Stufe fortfährt.

## Important notes
Kritische Kernphasen—Discovery, Extraktion, LLM-Evaluation und Synthese—lassen sich nicht deaktivieren, da sie zur Berechnung des GEO-Scores zwingend erforderlich sind. Bei deaktivierter OCR liefern reine Bild-PDFs keinen extrahierbaren Text und können vom LLM nicht bewertet werden.""",
        },
    },
    # 6. site-fetch-overview
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "site-fetch-overview",
                "version": 1,
                "title": "Site Fetch Diagnostic Sandbox Overview",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "site fetch tool",
                    "test url extraction",
                    "diagnostic sandbox",
                    "debug website crawler",
                ],
                "keywords": [
                    "site fetch",
                    "sandbox",
                    "crawler test",
                    "diagnostics",
                    "ad-hoc fetch",
                    "headers",
                ],
                "suggested_prompts": [
                    "What is the Site Fetch diagnostic sandbox?",
                    "How do I test URL scraping without creating a project?",
                ],
                "actions": ["open_site_fetch_admin", "open_dashboard"],
                "related_articles": [
                    "fetch-site",
                    "manual-page-evaluation",
                    "website-blocks-crawler",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
The Site Fetch diagnostic sandbox is an administrative utility for performing isolated, on-demand crawls of arbitrary web pages without creating a project or initiating a full audit pipeline.

## Steps
1. Select Site Fetch Admin from the left navigation sidebar.
2. Review the sandbox interface containing the single-URL fetch bar and diagnostics panel.
3. Enter any target URL to verify HTTP reachability, SSL handshake validity, and crawler access.
4. Inspect the resulting HTTP status codes, server headers, and extracted markdown text.
5. Use the preview pane to confirm whether main article content was successfully isolated from navigation boilerplate.

## What happens next?
The sandbox executes an isolated HTTP request using the standard GEOlyse crawler engine. It parses the document and displays raw diagnostic data directly in your browser session without altering database records.

## Important notes
Data generated in the Site Fetch sandbox is purely ephemeral. Results are not written to project history tables, recommendations dashboards, or benchmark scorecards. Use this tool to diagnose crawler blocking or verify content extraction before defining production crawl scopes.""",
        },
        "de": {
            "metadata": {
                "id": "site-fetch-overview",
                "version": 1,
                "title": "Übersicht über die Site-Fetch-Diagnosesandbox",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "site-fetch-werkzeug",
                    "url-extraktion testen",
                    "diagnose-sandbox",
                    "crawler debuggen",
                ],
                "keywords": [
                    "site-fetch",
                    "sandbox",
                    "crawler-test",
                    "diagnose",
                    "ad-hoc-abruf",
                    "header",
                ],
                "suggested_prompts": [
                    "Was ist die Site-Fetch-Diagnosesandbox?",
                    "Wie teste ich das Auslesen einer URL ohne neues Projekt?",
                ],
                "actions": ["open_site_fetch_admin", "open_dashboard"],
                "related_articles": [
                    "fetch-site",
                    "manual-page-evaluation",
                    "website-blocks-crawler",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Die Site-Fetch-Diagnosesandbox ist ein administratives Testwerkzeug für isolierte Ad-hoc-Abrufe beliebiger Webseiten, ohne dafür ein reguläres Projekt anlegen oder einen vollständigen Pipeline-Audit auslösen zu müssen.

## Steps
1. Wählen Sie im linken Hauptmenü den Eintrag Site-Fetch-Admin aus.
2. Machen Sie sich mit der Eingabeleiste und dem darunterliegenden Diagnosebereich für Verbindungsdetails vertraut.
3. Geben Sie eine Ziel-URL ein, um Netzwerk-Erreichbarkeit, SSL-Handshake und Crawler-Berechtigungen direkt zu testen.
4. Analysieren Sie die zurückgelieferten HTTP-Statuscodes, Server-Header und das bereinigte Markdown.
5. Prüfen Sie in der strukturierten Textvorschau, ob der redaktionelle Hauptinhalt sauber von Navigation und Fußzeilen getrennt wurde.

## What happens next?
Die Sandbox sendet eine isolierte HTTP-Anfrage über die Standard-Crawler-Engine von GEOlyse. Sie verarbeitet das HTML-Dokument und visualisiert alle Rohdaten unmittelbar in Ihrer Browser-Sitzung, ohne Änderungen an der Datenbank vorzunehmen.

## Important notes
Ergebnisse aus der Site-Fetch-Sandbox sind rein flüchtig. Es erfolgt keinerlei Speicherung in Projektverläufen, Aufgabenlisten oder Benchmark-Cluster-Scorecards. Das Werkzeug dient primär der Überprüfung von Crawler-Blockaden und Extraktionsregeln vor Beginn regulärer Audits.""",
        },
    },
    # 7. fetch-site
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "fetch-site",
                "version": 1,
                "title": "Fetching Ad-Hoc URLs with Site Fetch",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "fetch url diagnostics",
                    "test crawl single page",
                    "inspect raw html extraction",
                    "debug page response",
                ],
                "keywords": [
                    "fetch site",
                    "diagnostics",
                    "status code",
                    "response headers",
                    "extracted markdown",
                ],
                "suggested_prompts": [
                    "How do I fetch and inspect a single web page?",
                    "Where can I see extracted markdown for a specific URL?",
                ],
                "actions": ["open_site_fetch_admin"],
                "related_articles": [
                    "site-fetch-overview",
                    "website-blocks-crawler",
                    "robots-txt",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Fetching an ad-hoc URL with Site Fetch tests whether a target domain accepts the GEOlyse crawler user-agent, validates HTTP response codes, and lets you inspect extracted markdown and document headers.

## Steps
1. Go to Site Fetch Admin.
2. Paste the target URL (including https://) into the URL test field.
3. Choose whether to simulate standard browser headers or the official GEOlyse crawler bot agent.
4. Click Fetch URL to initiate the test connection.
5. Toggle between the Extracted Markdown, Raw HTML, Response Headers, and Metadata tabs to inspect the returned content.

## What happens next?
The diagnostic service sends the HTTP request, follows redirects up to the maximum redirect limit, strips HTML tags using the standard platform extractor, and renders the extracted text.

## Important notes
If the request returns HTTP 403 Forbidden or 429 Too Many Requests, the remote server has an active web application firewall (WAF) or rate limiter. Use the diagnostic response headers to verify whether Cloudflare or AWS WAF is challenging the connection.""",
        },
        "de": {
            "metadata": {
                "id": "fetch-site",
                "version": 1,
                "title": "Ad-hoc-Abruf von URLs mit Site-Fetch",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "url-diagnose abrufen",
                    "einzelne seite test-crawlen",
                    "rohe html-extraktion prüfen",
                    "seitenantwort analysieren",
                ],
                "keywords": [
                    "site-fetch",
                    "diagnose",
                    "statuscode",
                    "antwort-header",
                    "extrahiertes markdown",
                ],
                "suggested_prompts": [
                    "Wie rufe ich eine einzelne Webseite zur Prüfung ab?",
                    "Wo sehe ich das extrahierte Markdown einer bestimmten URL?",
                ],
                "actions": ["open_site_fetch_admin"],
                "related_articles": [
                    "site-fetch-overview",
                    "website-blocks-crawler",
                    "robots-txt",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der Ad-hoc-Abruf mit Site-Fetch überprüft unmittelbar, ob ein Zielserver den GEOlyse-Crawler-User-Agent akzeptiert, analysiert Statuscodes und erlaubt eine gründliche Begutachtung von extrahiertem Markdown und Server-Headern.

## Steps
1. Öffnen Sie die Administrationsoberfläche von Site-Fetch-Admin.
2. Fügen Sie die vollständige Zieladresse (inklusive vorangestelltem https://) in das Eingabefeld ein.
3. Wählen Sie aus, ob die Anfrage mit Standard-Browser-Headern oder der offiziellen GEOlyse-Crawler-Kennung erfolgen soll.
4. Klicken Sie auf den Button URL abrufen, um den Testverbindungsaufbau auszulösen.
5. Wechseln Sie flexibel zwischen den Reitern Extrahiertes Markdown, Rohes HTML, Antwort-Header und Metadaten, um alle Details zu analysieren.

## What happens next?
Der Diagnosedienst führt den Abruf durch, folgt eventuellen HTTP-Weiterleitungen bis zum festgelegten Limit, bereinigt HTML-Tags mit dem Standardextraktor und stellt den Text lesbar dar.

## Important notes
Erhält die Anfrage den Antwortcode HTTP 403 Forbidden oder 429 Too Many Requests, blockiert eine vorgeschaltete Web Application Firewall (WAF) oder ein Ratenbegrenzer den Zugriff. Prüfen Sie anhand der Server-Header, ob Schutzsysteme wie Cloudflare eine Freigabe erfordern.""",
        },
    },
    # 8. manual-page-evaluation
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "manual-page-evaluation",
                "version": 1,
                "title": "Running Manual AI Page Evaluation",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "evaluate page manually",
                    "test llm scoring",
                    "manual criteria evaluation",
                    "run test evaluation",
                ],
                "keywords": [
                    "manual evaluation",
                    "llm test",
                    "criteria scoring",
                    "extracted text",
                    "prompt test",
                ],
                "suggested_prompts": [
                    "How can I test AI evaluation on a sample page?",
                    "Can I run manual criteria scoring on custom text?",
                ],
                "actions": ["open_site_fetch_admin", "open_ai_pipeline_admin"],
                "related_articles": [
                    "site-fetch-overview",
                    "force-ai-evaluation",
                    "content-types-and-criteria",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Manual Page Evaluation allows administrators to submit custom markdown text or freshly fetched web pages directly to the LLM evaluation engine to test scoring behavior across canonical criteria without running a project audit.

## Steps
1. Open Site Fetch Admin and fetch a web page, or navigate to Manual Evaluation.
2. In the text editor panel, paste or edit the markdown content you want to evaluate.
3. Select which of the six canonical criteria to evaluate (Coverage, Evidence, Coherence, Clarity, Authority, Citation).
4. Select the target document persona: Web Page or Academic Document.
5. Click Run Evaluation to send the payload to the LLM scoring service.
6. Review the resulting numerical scores, qualitative reasoning, and highlighted evidence quotes.

## What happens next?
The LLM evaluates the payload synchronously using active prompt templates and displays individual criterion scores alongside generated recommendations and evidence citations.

## Important notes
Manual evaluations are strictly for administrative calibration and testing. Scores generated in this sandbox are not saved to any project dashboard, do not alter historical data, and do not consume project run quotas.""",
        },
        "de": {
            "metadata": {
                "id": "manual-page-evaluation",
                "version": 1,
                "title": "Manuelle Durchführung von KI-Seitenevaluationen",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "seite manuell bewerten",
                    "llm-bewertung testen",
                    "manuelle kriterienbewertung",
                    "testbewertung ausführen",
                ],
                "keywords": [
                    "manuelle bewertung",
                    "llm-test",
                    "kriterien-scoring",
                    "extrahierter text",
                    "prompt-test",
                ],
                "suggested_prompts": [
                    "Wie kann ich die KI-Bewertung an einer Beispielseite testen?",
                    "Kann ich eine manuelle Kriterienbewertung für eigenen Text ausführen?",
                ],
                "actions": ["open_site_fetch_admin", "open_ai_pipeline_admin"],
                "related_articles": [
                    "site-fetch-overview",
                    "force-ai-evaluation",
                    "content-types-and-criteria",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Die manuelle Seitenevaluation ermöglicht es Administratoren, eigene Texte oder abgerufene Seiten direkt an das LLM zu senden, um die Notengebung der sechs kanonischen Kriterien ohne regulären Audit-Lauf zu testen.

## Steps
1. Öffnen Sie Site-Fetch-Admin und rufen Sie eine Seite ab oder wechseln Sie zu Manuelle Evaluation.
2. Fügen Sie im Textfeld den zu prüfenden Markdown-Inhalt ein oder passen Sie ihn an.
3. Wählen Sie die zu prüfenden Kriterien (Coverage, Evidence, Coherence, Clarity, Authority, Citation).
4. Bestimmen Sie den Dokumenttyp: Standard-Webseite oder Akademisches Dokument.
5. Klicken Sie auf Evaluation ausführen, um den Inhalt an das Sprachmodell zu übermitteln.
6. Prüfen Sie die Teilnoten, Begründungstexte und extrahierten Belegzitate.

## What happens next?
Das LLM bewertet den Text synchron anhand der aktuellen Prompt-Vorlagen und liefert Noten, Belege sowie Optimierungsvorschläge direkt in die Ansicht.

## Important notes
Manuelle Evaluationen dienen rein zu Kalibrierungs- und Testzwecken. Die erzeugten Resultate fließen in keine Projekt-Scorecard ein, verändern keine Verlaufsdaten und belasten keine Projektkontingente.""",
        },
    },
    # 9. force-ai-evaluation
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "force-ai-evaluation",
                "version": 1,
                "title": "Forcing AI Evaluation on Existing Content",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "force ai evaluation",
                    "re-evaluate without crawl",
                    "bypass evaluation cache",
                    "refresh criteria scores",
                ],
                "keywords": [
                    "force evaluation",
                    "bypass cache",
                    "re-score",
                    "llm evaluation",
                    "extracted content",
                ],
                "suggested_prompts": [
                    "How do I re-evaluate page content without re-crawling?",
                    "What does Force AI Evaluation do?",
                ],
                "actions": ["open_ai_pipeline_admin", "open_history"],
                "related_articles": [
                    "ai-pipeline-steps",
                    "manual-page-evaluation",
                    "analysis-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Force AI Evaluation instructs the pipeline to bypass cached evaluation results and re-run LLM criteria scoring across existing extracted page and document snapshots without repeating the network crawl or PDF extraction stages.

## Steps
1. Open AI Pipeline Admin or access a specific project's Analysis History.
2. Select the target run or specific page record you need to re-score.
3. Click the Force AI Evaluation button located in the admin actions dropdown.
4. Choose whether to re-evaluate all six criteria or only selected criteria (such as Authority and Citation).
5. Confirm the action to dispatch evaluation jobs to the worker queue.

## What happens next?
The system retrieves previously stored document markdown from the database, feeds it to the active LLM evaluator, updates the criteria scores and recommendations, and triggers synthesis to recalculate the project GEO score.

## Important notes
Forcing AI evaluation consumes LLM API tokens. This utility is ideal when you have updated prompt templates or rubric definitions and want to see their effect on existing project data without placing load on external web servers through re-crawling.""",
        },
        "de": {
            "metadata": {
                "id": "force-ai-evaluation",
                "version": 1,
                "title": "Erzwingen der KI-Evaluation für bestehende Inhalte",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "ki-evaluation erzwingen",
                    "ohne crawl neu bewerten",
                    "evaluations-cache umgehen",
                    "kriteriennoten aktualisieren",
                ],
                "keywords": [
                    "evaluation erzwingen",
                    "cache umgehen",
                    "neu bewerten",
                    "llm-evaluation",
                    "extrahierter inhalt",
                ],
                "suggested_prompts": [
                    "Wie bewerte ich Inhalte neu, ohne erneut zu crawlen?",
                    "Was bewirkt die Option KI-Evaluation erzwingen?",
                ],
                "actions": ["open_ai_pipeline_admin", "open_history"],
                "related_articles": [
                    "ai-pipeline-steps",
                    "manual-page-evaluation",
                    "analysis-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Die Funktion KI-Evaluation erzwingen umgeht zwischengespeicherte Ergebnisse und führt die LLM-Benotung für bereits extrahierte Seiten und PDFs erneut durch, ohne den Web-Crawl oder die PDF-Extraktion zu wiederholen.

## Steps
1. Öffnen Sie KI-Pipeline-Admin oder den Analyse-Verlauf eines konkreten Projekts.
2. Wählen Sie den gewünschten Lauf oder den betreffenden Seitendatensatz aus.
3. Klicken Sie im Aktionsmenü auf KI-Evaluation erzwingen.
4. Wählen Sie, ob alle sechs Kriterien oder nur bestimmte Kriterien neu bewertet werden sollen.
5. Bestätigen Sie den Vorgang, um die Aufträge an die Worker-Warteschlange zu übergeben.

## What happens next?
Das System lädt das gespeicherte Markdown aus der Datenbank, bewertet es mit den aktiven Prompts neu, aktualisiert Kriterienwerte und Empfehlungen und stößt die Synthese zur Neuberechnung des GEO-Scores an.

## Important notes
Das Erzwingen der Evaluation verbraucht LLM-Token. Die Funktion eignet sich ideal nach Anpassung von Prompt-Vorlagen, um deren Auswirkungen auf bestehende Daten zu prüfen, ohne externe Webserver durch erneutes Crawlen zu belasten.""",
        },
    },
    # 10. analysis-limits
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "analysis-limits",
                "version": 1,
                "title": "Configuring Global Analysis Limits and Concurrency",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "configure analysis limits",
                    "set crawler concurrency",
                    "manage worker limits",
                    "rate limit settings",
                ],
                "keywords": [
                    "analysis limits",
                    "concurrency",
                    "worker pool",
                    "rate limits",
                    "crawler timeout",
                ],
                "suggested_prompts": [
                    "Where do I configure crawler concurrency and timeouts?",
                    "How do I prevent pipeline workers from overloading external servers?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-overview",
                    "slow-analysis",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Analysis Limits settings regulate concurrent crawler threads, per-domain request rate limits, maximum crawl depth defaults, request timeouts, and LLM query batching across the entire GEOlyse installation.

## Steps
1. Navigate to AI Pipeline Admin and switch to the Limits tab.
2. Adjust Concurrent Crawl Workers to set the maximum number of parallel HTTP connections.
3. Configure Domain Rate Limiting (in milliseconds between requests) to prevent tripping remote firewalls.
4. Set Request Timeout boundaries to terminate unresponsive external server connections.
5. Define Maximum PDF File Size to avoid processing oversized documents.
6. Click Save Limits to update the global worker rules.

## What happens next?
The Prefect pipeline orchestrator and crawler worker pools apply the updated limits to all active and newly queued analysis runs, ensuring compliant, polite crawling.

## Important notes
Decreasing concurrency and increasing request delays prevents audited university servers from returning HTTP 429 rate limit errors, but increases total audit time. Higher concurrency requires adequate host memory and outbound network bandwidth.""",
        },
        "de": {
            "metadata": {
                "id": "analysis-limits",
                "version": 1,
                "title": "Konfiguration globaler Analyse-Grenzwerte und Nebenläufigkeit",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "analyse-grenzwerte konfigurieren",
                    "crawler-nebenläufigkeit festlegen",
                    "worker-limits verwalten",
                    "ratenbegrenzung einstellen",
                ],
                "keywords": [
                    "analyse-grenzwerte",
                    "nebenläufigkeit",
                    "worker-pool",
                    "ratenbegrenzung",
                    "crawler-timeout",
                ],
                "suggested_prompts": [
                    "Wo konfiguriere ich Crawler-Nebenläufigkeit und Timeouts?",
                    "Wie verhindere ich eine Überlastung externer Server durch Worker?",
                ],
                "actions": ["open_ai_pipeline_admin"],
                "related_articles": [
                    "ai-pipeline-overview",
                    "slow-analysis",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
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
Geringere Nebenläufigkeit und längere Pausenintervalle verhindern zuverlässig HTTP-429-Blockaden durch Hochschulserver, verlängern jedoch die Gesamtlaufzeit der Audits. Höhere Werte setzen ausreichende Server-Ressourcen und eine stabile Netzwerkbandbreite voraus.""",
        },
    },
    # 11. admin-safety
    {
        "category": "admin",
        "en": {
            "metadata": {
                "id": "admin-safety",
                "version": 1,
                "title": "Administrative Safety and Operational Boundaries",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "admin safety rules",
                    "immutable audit logs",
                    "prompt change caution",
                    "admin security boundaries",
                ],
                "keywords": [
                    "admin safety",
                    "security",
                    "immutable logs",
                    "single-admin",
                    "operational boundaries",
                ],
                "suggested_prompts": [
                    "What safety guidelines should administrators follow?",
                    "Do prompt changes affect previous audit results?",
                ],
                "actions": ["open_ai_pipeline_admin", "open_account"],
                "related_articles": [
                    "ai-pipeline-prompts",
                    "analysis-limits",
                    "permission-problem",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse enforces strict administrative safety boundaries: pipeline prompt modifications apply solely to future analyses, historical run records remain immutable, and access is protected by a single-admin authentication model.

## Steps
1. Before modifying prompt templates or scoring criteria, test alterations in the Site Fetch sandbox.
2. Review current pipeline limits and worker allocations before adjusting concurrency settings.
3. Manage administrator credentials exclusively through secure password managers.
4. Regularly inspect audit logs in Analysis History to monitor pipeline stability.
5. If administrative access needs revocation, sign out to immediately invalidate active JWT session tokens.

## What happens next?
The platform enforces operational constraints at the API level. Completed audits, historical GEO score charts, and formal reports cannot be modified or overwritten by administrative configuration changes.

## Important notes
GEOlyse uses a single-admin architecture without multi-tenant workspaces. Any administrative modification directly affects all projects across the platform. Never share administrative credentials or leave unattended sessions active on shared computers.""",
        },
        "de": {
            "metadata": {
                "id": "admin-safety",
                "version": 1,
                "title": "Administrative Sicherheitsgrenzen und Betriebsrichtlinien",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "admin-sicherheitsregeln",
                    "unveränderliche logs",
                    "vorsicht bei prompt-änderung",
                    "administrative sicherheitsgrenzen",
                ],
                "keywords": [
                    "admin-sicherheit",
                    "sicherheit",
                    "unveränderliche logs",
                    "single-admin",
                    "betriebsgrenzen",
                ],
                "suggested_prompts": [
                    "Welche Sicherheitsrichtlinien gelten für Administratoren?",
                    "Beeinflussen Prompt-Änderungen vergangene Audit-Ergebnisse?",
                ],
                "actions": ["open_ai_pipeline_admin", "open_account"],
                "related_articles": [
                    "ai-pipeline-prompts",
                    "analysis-limits",
                    "permission-problem",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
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
GEOlyse arbeitet mit einem strikten Single-Admin-Modell ohne mandantenfähige Team-Rollen oder Nutzergruppen. Alle vorgenommenen Einstellungen gelten unmittelbar übergreifend für alle Projekte im System. Teilen Sie administrative Zugangsdaten niemals mit Unbefugten.""",
        },
    },
]
