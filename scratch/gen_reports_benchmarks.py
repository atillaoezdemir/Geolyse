"""Generator script for GEOlyse Reports (14 topics) and Benchmarks (19 topics) help articles.
Generates 66 articles total (33 EN + 33 DE) and validates them against schema and word count rules.
"""
from __future__ import annotations

import sys
from pathlib import Path

project_root = Path(".").resolve()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from scratch.builder_utils import make_article, validate_catalog


def generate_all():
    articles_data = []

    # =========================================================================
    # REPORTS (14 Topics)
    # =========================================================================

    # 1. reports-overview
    articles_data.append({
        "category": "reports",
        "id": "reports-overview",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["formal-report-overview", "dashboard-analytics", "export-report-data"],
        "en": {
            "title": "Reports Overview and Executive Deliverables",
            "intents": [
                "view reports",
                "access executive deliverables",
                "open project reports hub",
                "find audit exports",
            ],
            "keywords": [
                "reports",
                "deliverables",
                "formal report",
                "analytics",
                "exports",
                "executive summary",
            ],
            "prompts": [
                "Where do I find all generated audit reports?",
                "How does the reports section work in GEOlyse?",
            ],
            "short_answer": (
                "The Reports section in GEOlyse is the centralized hub for executive deliverables, formal audit "
                "reports, and structured data exports. From here, administrators and faculty leads can generate publication-ready "
                "PDF audits, review historical report versions, inspect criteria radar charts, and export raw score data."
            ),
            "steps": [
                "Navigate to your project using the navigation sidebar or project switcher.",
                "Select the Reports tab from the project sub-navigation to open the deliverables overview.",
                "Review the latest formal report status card and criteria performance summary.",
                "Click on Generate Formal Report or choose a past report from the archive table to inspect findings.",
            ],
            "what_happens_next": (
                "Selecting an existing report opens the in-browser preview with executive narratives and criteria scores. "
                "Triggering a new report initiates an asynchronous synthesis task that compiles data from the latest completed "
                "analysis run into an immutable audit document."
            ),
            "important_notes": [
                "Reports rely on completed analysis runs; pending or failed runs cannot supply data for formal deliverables.",
                "The overview displays high-level score distributions across the six canonical criteria: Coverage, Evidence, Coherence, Clarity, Authority, and Citation.",
                "All historical formal reports are permanently archived with unique document numbers and verification checksums.",
            ],
        },
        "de": {
            "title": "Berichte-Übersicht und Management-Ergebnisse",
            "intents": [
                "Berichte ansehen",
                "Ergebnisberichte öffnen",
                "Audit-Exporte finden",
                "Management-Berichte aufrufen",
            ],
            "keywords": [
                "Berichte",
                "Prüfbericht",
                "Ergebnisse",
                "Exporte",
                "Management",
                "Audit",
            ],
            "prompts": [
                "Wo finde ich alle generierten Prüfberichte?",
                "Wie funktioniert der Berichte-Bereich in GEOlyse?",
            ],
            "short_answer": (
                "Der Berichte-Bereich in GEOlyse ist die zentrale Anlaufstelle für Management-Ergebnisse, formelle "
                "Audit-Dokumente und strukturierte Datenexporte. Fakultätsleitungen und Administratoren können hier druckreife "
                "PDF-Prüfberichte erstellen, archivierte Versionen vergleichen und Kriterien-Diagramme analysieren."
            ),
            "steps": [
                "Wählen Sie das gewünschte Projekt über die Seitenleiste oder Projektliste aus.",
                "Klicken Sie in der Projekt-Navigation auf den Reiter Berichte, um die Übersicht zu öffnen.",
                "Prüfen Sie den aktuellen Berichtstatus und die Score-Zusammenfassung der sechs Bewertungskriterien.",
                "Klicken Sie auf Formellen Bericht erstellen oder wählen Sie einen archivierten Bericht aus der Tabelle aus.",
            ],
            "what_happens_next": (
                "Beim Klick auf einen Bericht öffnet sich die direkte In-Browser-Vorschau mit Management-Zusammenfassung. "
                "Wird eine neue Berichterstellung angestoßen, verarbeitet das System die Daten des letzten abgeschlossenen "
                "Analyselaufs asynchron zu einem unveränderlichen Prüfdokument."
            ),
            "important_notes": [
                "Berichte setzen einen vollständig abgeschlossenen Analyselauf mit synthetisierten Scores voraus.",
                "Die Übersicht zeigt Score-Werte für alle sechs kanonischen Kriterien: Coverage, Evidence, Coherence, Clarity, Authority und Citation.",
                "Alle erstellten Berichte werden im Archiv mit unveränderlicher Dokumentennummer und Prüfsumme gesichert.",
            ],
        },
    })

    # 2. formal-report-overview
    articles_data.append({
        "category": "reports",
        "id": "formal-report-overview",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["formal-report-prerequisites", "generate-formal-report", "download-formal-report"],
        "en": {
            "title": "Formal Audit Reports Overview",
            "intents": [
                "what is a formal report",
                "formal audit report overview",
                "executive audit deliverable",
                "publication-ready report",
            ],
            "keywords": [
                "formal report",
                "executive report",
                "audit",
                "canonical criteria",
                "immutability",
                "pdf",
            ],
            "prompts": [
                "What is included in a GEOlyse formal report?",
                "How do formal audit reports differ from dashboard views?",
            ],
            "short_answer": (
                "A formal report in GEOlyse is an immutable, publication-ready audit document compiled from a single completed "
                "pipeline run. It delivers an AI-synthesized executive narrative, comprehensive score breakdowns across all six "
                "canonical criteria, key page findings, high-priority recommendations, and a cryptographically verifiable PDF."
            ),
            "steps": [
                "Open the Reports screen within your project.",
                "Locate the Formal Reports panel detailing current and historical reports.",
                "Click on any completed report row to view the full executive narrative and score breakdown.",
                "Use the PDF download option to export the document for academic deans, web editors, or leadership.",
            ],
            "what_happens_next": (
                "The report presents an executive overview summarizing institutional visibility across AI answer engines like ChatGPT, "
                "Perplexity, and Gemini. Each criterion is thoroughly evaluated with concrete excerpts, evidence citations, and remediation steps."
            ),
            "important_notes": [
                "Formal reports are immutable snapshots: once generated, their text, scores, and document numbers never change.",
                "Evaluations strictly adhere to the six canonical criteria: Coverage, Evidence, Coherence, Clarity, Authority, and Citation.",
                "Each generated PDF includes an authentic SHA-256 checksum and official document registration number.",
            ],
        },
        "de": {
            "title": "Formelle Prüfberichte im Überblick",
            "intents": [
                "Was ist ein formeller Bericht",
                "Prüfbericht Überblick",
                "formelle Audits",
                "Management-Audit",
            ],
            "keywords": [
                "formeller Bericht",
                "Prüfbericht",
                "Audit",
                "kanonische Kriterien",
                "Unveränderlichkeit",
                "PDF",
            ],
            "prompts": [
                "Was beinhaltet ein formeller GEOlyse-Bericht?",
                "Wie unterscheiden sich formelle Berichte von Dashboard-Ansichten?",
            ],
            "short_answer": (
                "Ein formeller Bericht in GEOlyse ist ein unveränderliches, druckreifes Prüfdokument, das aus einem abgeschlossenen "
                "Analyselauf erstellt wird. Er enthält ein KI-synthetisiertes Management-Narrativ, detaillierte Bewertungen aller sechs "
                "kanonischen Kriterien, Belegnachweise untersuchter Webseiten sowie ein manipulationssicheres PDF."
            ),
            "steps": [
                "Öffnen Sie den Bereich Berichte innerhalb Ihres Projekts.",
                "Navigieren Sie zum Bereich der formellen Berichte mit Übersicht aktueller und früherer Versionen.",
                "Wählen Sie einen fertiggestellten Bericht aus, um die detaillierten Bewertungen einzusehen.",
                "Nutzen Sie den PDF-Download zur Weitergabe an Hochschulleitung, Dekanat oder Web-Redaktion.",
            ],
            "what_happens_next": (
                "Der Bericht bietet eine strategische Einordnung der Hochschul-Sichtbarkeit in generativen KI-Systemen wie ChatGPT, "
                "Perplexity und Gemini. Alle Kriterien werden mit Originalzitaten und konkreten Handlungsempfehlungen aufgeschlüsselt."
            ),
            "important_notes": [
                "Formelle Berichte sind unveränderliche Snapshots: Scores und Texte können nach der Erstellung nicht mehr nachträglich geändert werden.",
                "Die Prüfung basiert standardisiert auf den sechs kanonischen Kriterien: Coverage, Evidence, Coherence, Clarity, Authority und Citation.",
                "Jedes Dokument erhält eine eindeutige Dokumentennummer sowie eine kryptografische SHA-256-Prüfsumme.",
            ],
        },
    })

    # 3. formal-report-prerequisites
    articles_data.append({
        "category": "reports",
        "id": "formal-report-prerequisites",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["generate-formal-report", "formal-report-overview", "formal-report-failed"],
        "en": {
            "title": "Formal Report Prerequisites",
            "intents": [
                "prerequisites for formal report",
                "why can't I generate a report",
                "report generation requirements",
                "audit completion prerequisites",
            ],
            "keywords": [
                "prerequisites",
                "pipeline run",
                "synthesis stage",
                "completed status",
                "requirements",
                "formal report",
            ],
            "prompts": [
                "What do I need before generating a formal report?",
                "Why is the generate formal report button disabled?",
            ],
            "short_answer": (
                "To generate a formal report, your project must have at least one successfully completed analysis run. "
                "The pipeline run must have finished all crawl, extraction, PDF evaluation, and synthesis stages without "
                "fatal errors so that comprehensive scores and content snapshots are available."
            ),
            "steps": [
                "Navigate to the Analysis History screen for your project.",
                "Verify that at least one pipeline run displays the green Completed status badge.",
                "Confirm that page findings and GEO scores are populated in the Project Overview.",
                "Return to the Reports screen, where the Generate Formal Report action will be enabled.",
            ],
            "what_happens_next": (
                "When prerequisites are met, opening the generation modal allows you to pick the source completed run "
                "and preferred report language. If an analysis run is still in progress, you must wait until synthesis finishes."
            ),
            "important_notes": [
                "Queued, running, cancelled, or failed pipeline runs cannot be used as the data source for formal reports.",
                "Projects with zero analyzed pages or missing LLM evaluation snapshots cannot produce an audit narrative.",
                "If multiple completed runs exist, GEOlyse defaults to the most recent run while allowing you to choose older runs.",
            ],
        },
        "de": {
            "title": "Voraussetzungen für formelle Berichte",
            "intents": [
                "Voraussetzungen für Bericht",
                "Warum kann ich keinen Bericht erstellen",
                "Anforderungen Prüfbericht",
                "abgeschlossenes Audit nötig",
            ],
            "keywords": [
                "Voraussetzungen",
                "Pipeline-Lauf",
                "Synthese",
                "abgeschlossen",
                "Anforderungen",
                "Prüfbericht",
            ],
            "prompts": [
                "Was benötige ich vor der Erstellung eines formellen Berichts?",
                "Warum ist der Button zur Berichterstellung deaktiviert?",
            ],
            "short_answer": (
                "Für die Erstellung eines formellen Berichts muss Ihr Projekt über mindestens einen erfolgreich abgeschlossenen "
                "Analyselauf verfügen. Der Pipeline-Lauf muss Crawling, Text- und PDF-Extraktion sowie die finale Score-Synthese "
                "vollständig und fehlerfrei durchlaufen haben."
            ),
            "steps": [
                "Öffnen Sie den Bereich Analyse-Historie innerhalb Ihres Projekts.",
                "Prüfen Sie, ob mindestens ein Lauf mit dem grünen Status 'Abgeschlossen' verzeichnet ist.",
                "Stellen Sie sicher, dass Seitenbefunde und GEO-Scores in der Projektübersicht berechnet wurden.",
                "Wechseln Sie zum Reiter Berichte; der Button zur Berichterstellung ist nun aktiv.",
            ],
            "what_happens_next": (
                "Sobald alle Voraussetzungen erfüllt sind, können Sie im Erstellungsdialog den gewünschten Quelllauf "
                "sowie die Zielsprache auswählen. Läuft derzeit noch eine Analyse, muss deren Abschluss abgewartet werden."
            ),
            "important_notes": [
                "Wartende, aktive, abgebrochene oder fehlgeschlagene Pipeline-Läufe können nicht als Datenquelle dienen.",
                "Projekte ohne gecrawlte Seiten oder ohne KI-Evaluierungsdaten können keinen narrativen Bericht erzeugen.",
                "Sind mehrere Läufe vorhanden, wählt GEOlyse standardmäßig den jüngsten Lauf, erlaubt jedoch auch ältere Läufe.",
            ],
        },
    })

    # 4. generate-formal-report
    articles_data.append({
        "category": "reports",
        "id": "generate-formal-report",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["formal-report-status", "formal-report-prerequisites", "formal-report-language"],
        "en": {
            "title": "Generating a Formal Report",
            "intents": [
                "generate formal report",
                "create audit report",
                "start report generation",
                "trigger formal audit",
            ],
            "keywords": [
                "generate report",
                "formal report",
                "language selection",
                "audit",
                "narrative synthesis",
                "pipeline",
            ],
            "prompts": [
                "How do I generate a formal audit report?",
                "Can I create a formal report from an older analysis run?",
            ],
            "short_answer": (
                "You generate a formal report directly from the Reports screen by selecting an eligible completed analysis run, "
                "choosing the deliverable language (English or German), and confirming the generation action. The pipeline asynchronously "
                "creates the narrative and renders the PDF."
            ),
            "steps": [
                "Go to the Reports section of your project.",
                "Click the Generate Formal Report button in the header or empty state card.",
                "Select the source analysis run from the dropdown menu (defaults to the latest completed audit).",
                "Choose your desired output language: English or German.",
                "Click Start Generation to dispatch the background synthesis worker.",
            ],
            "what_happens_next": (
                "A new report entry is added to the history table with the Generating status. The narrative synthesis engine "
                "analyzes criteria scores, formulates recommendations, and compiles the layout into a PDF. You will see the status change to Completed."
            ),
            "important_notes": [
                "Report generation typically completes in 15 to 45 seconds depending on server capacity and LLM response times.",
                "Generating a report does not re-crawl the website; it uses the snapshot data captured during the selected run.",
                "You can safely navigate away from the page while generation runs in the background.",
            ],
        },
        "de": {
            "title": "Formellen Bericht erstellen",
            "intents": [
                "formellen Bericht erstellen",
                "Audit-Bericht generieren",
                "Berichterstellung starten",
                "Prüfbericht anstoßen",
            ],
            "keywords": [
                "Bericht erstellen",
                "formeller Bericht",
                "Sprachauswahl",
                "Audit",
                "Synthese",
                "Generierung",
            ],
            "prompts": [
                "Wie erstelle ich einen formellen Prüfbericht?",
                "Kann ich einen Bericht aus einem früheren Analyselauf erstellen?",
            ],
            "short_answer": (
                "Sie erstellen einen formellen Bericht direkt im Bereich Berichte, indem Sie einen abgeschlossenen Analyselauf "
                "auswählen, die Zielsprache (Deutsch oder Englisch) festlegen und die Generierung starten. Die Pipeline erzeugt das "
                "Narrativ und rendert das PDF anschließend im Hintergrund."
            ),
            "steps": [
                "Öffnen Sie den Reiter Berichte in Ihrem Projekt.",
                "Klicken Sie auf den Button Formellen Bericht erstellen.",
                "Wählen Sie im Dialog den gewünschten Quelllauf aus der Liste abgeschlossener Audits.",
                "Legen Sie die Zielsprache für das Dokument fest (Deutsch oder Englisch).",
                "Klicken Sie auf Generierung starten, um den asynchronen Hintergrundprozess auszulösen.",
            ],
            "what_happens_next": (
                "In der Berichtshistorie erscheint ein neuer Eintrag mit dem Status 'Wird generiert'. Das System formuliert die "
                "Management-Zusammenfassung, berechnet Kriterien-Radare und rendert das PDF. Nach Fertigstellung wechselt der Status auf 'Abgeschlossen'."
            ),
            "important_notes": [
                "Die Generierung dauert in der Regel zwischen 15 und 45 Sekunden, abhängig von der Auslastung der KI-Schnittstelle.",
                "Beim Erstellen wird die Website nicht erneut gecrawlt; es werden die bestehenden Snapshots des Laufs ausgewertet.",
                "Sie können die Ansicht während der Generierung bedenkenlos verlassen; der Vorgang läuft zuverlässig im Hintergrund weiter.",
            ],
        },
    })

    # 5. formal-report-language
    articles_data.append({
        "category": "reports",
        "id": "formal-report-language",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["generate-formal-report", "download-formal-report", "formal-report-preview"],
        "en": {
            "title": "Formal Report Language Selection",
            "intents": [
                "change report language",
                "generate report in German",
                "formal report language options",
                "English audit report",
            ],
            "keywords": [
                "report language",
                "german",
                "english",
                "bilingual narrative",
                "executive summary",
                "translation",
            ],
            "prompts": [
                "Can I generate a formal report in German?",
                "Does the report language depend on the website language?",
            ],
            "short_answer": (
                "GEOlyse supports generating formal reports in both English and German. The selected report language determines "
                "the entire executive narrative, criteria descriptions, section headings, and recommendations, regardless of the "
                "original language of your audited website."
            ),
            "steps": [
                "Open the Reports section and initiate report generation.",
                "In the language dropdown, select either English (en) or German (de).",
                "Verify your selection before clicking generate, as the generated document language is immutable once compiled.",
                "If you require both languages for the same audit, generate a second report targeting the alternate language.",
            ],
            "what_happens_next": (
                "The narrative synthesis engine uses prompt templates localized specifically for German academic administration "
                "or international English executive presentation. All metric labels and recommendation steps align with the chosen locale."
            ),
            "important_notes": [
                "Audited website pages in German can be compiled into an English formal report and vice versa.",
                "Quoted page excerpts retain their original source language inside evidence citation blocks for authenticity.",
                "Document numbers and verification hashes are uniquely assigned to each language version independently.",
            ],
        },
        "de": {
            "title": "Sprachauswahl für formelle Berichte",
            "intents": [
                "Berichtssprache ändern",
                "Bericht auf Deutsch erstellen",
                "Sprachoptionen Prüfbericht",
                "englischer Prüfbericht",
            ],
            "keywords": [
                "Berichtssprache",
                "Deutsch",
                "Englisch",
                "zweisprachig",
                "Management-Zusammenfassung",
                "Sprachauswahl",
            ],
            "prompts": [
                "Kann ich einen formellen Bericht auf Deutsch erstellen?",
                "Hängt die Berichtssprache von der Sprache der Website ab?",
            ],
            "short_answer": (
                "GEOlyse unterstützt die Erstellung formeller Berichte auf Deutsch und Englisch. Die gewählte Berichtssprache "
                "steuert die gesamte Management-Zusammenfassung, Kriterienbeschreibungen, Kapitelüberschriften und Handlungsempfehlungen, "
                "unabhängig von der Ausgangssprache der auditierten Webseiten."
            ),
            "steps": [
                "Öffnen Sie den Berichte-Bereich und starten Sie die Berichterstellung.",
                "Wählen Sie im Auswahlfeld die gewünschte Sprache: Deutsch (de) oder Englisch (en).",
                "Prüfen Sie die Auswahl vor der Bestätigung, da die Sprachfassung nach der Erstellung fixiert ist.",
                "Benötigen Sie beide Sprachfassungen, erstellen Sie einfach einen zweiten Bericht mit der jeweils anderen Sprache.",
            ],
            "what_happens_next": (
                "Die KI-Synthese nutzt spezifische Sprachvorlagen für deutsche Hochschulgremien oder internationale "
                "Präsentationen. Sämtliche Kriterienbewertungen und Optimierungsvorschläge werden vollständig in der Zielsprache formuliert."
            ),
            "important_notes": [
                "Deutsche Hochschulseiten können problemlos als englischer Bericht aufbereitet werden und umgekehrt.",
                "Direkt zitierte Belegstellen aus Webseiten bleiben zur Wahrung der Nachvollziehbarkeit im Originalwortlaut erhalten.",
                "Jede Sprachversion erhält eine eigene, unabhängige Dokumentennummer im Archiv.",
            ],
        },
    })

    # 6. formal-report-status
    articles_data.append({
        "category": "reports",
        "id": "formal-report-status",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["generate-formal-report", "formal-report-failed", "formal-report-preview"],
        "en": {
            "title": "Formal Report Generation Statuses",
            "intents": [
                "check report status",
                "report generation progress",
                "formal report lifecycle",
                "queued generating completed",
            ],
            "keywords": [
                "report status",
                "queued",
                "generating",
                "completed",
                "failed",
                "lifecycle",
            ],
            "prompts": [
                "How long does formal report generation take?",
                "What does the generating status mean for reports?",
            ],
            "short_answer": (
                "A formal report progresses through four distinct lifecycle states: Queued, Generating, Completed, or Failed. "
                "The Reports screen automatically reflects state transitions as the backend synthesizes findings and builds the deliverable."
            ),
            "steps": [
                "Trigger report generation from the Reports screen.",
                "Observe the status badge in the reports archive table.",
                "Wait while the status displays Queued (waiting for worker) or Generating (LLM narrative synthesis active).",
                "Once the badge changes to Completed, click the row to preview or download your audit.",
            ],
            "what_happens_next": (
                "When status reaches Completed, the document number, file name, generation timestamp, and SHA-256 hash are "
                "permanently recorded. The in-browser preview and PDF download buttons become immediately active."
            ),
            "important_notes": [
                "Queued indicates that the generation task is scheduled and waiting for an available synthesis worker.",
                "Generating indicates active processing: criteria evaluation aggregation, executive text synthesis, and PDF compilation.",
                "If generation encounters a fatal error, the status transitions to Failed with error details displayed in the table.",
            ],
        },
        "de": {
            "title": "Status der Berichterstellung",
            "intents": [
                "Berichtsstatus prüfen",
                "Fortschritt der Berichterstellung",
                "Statuszyklen Prüfbericht",
                "wartend wird generiert abgeschlossen",
            ],
            "keywords": [
                "Berichtsstatus",
                "in Warteschlange",
                "Generierung",
                "abgeschlossen",
                "fehlgeschlagen",
                "Lebenszyklus",
            ],
            "prompts": [
                "Wie lange dauert die Berichterstellung?",
                "Was bedeutet der Status 'Wird generiert'?",
            ],
            "short_answer": (
                "Ein formeller Bericht durchläuft vier definierte Lebenszyklus-Status: In Warteschlange (Queued), Wird generiert (Generating), "
                "Abgeschlossen (Completed) oder Fehlgeschlagen (Failed). Der Berichte-Bereich aktualisiert den Status fortlaufend automatisch."
            ),
            "steps": [
                "Starten Sie die Erstellung eines Berichts im Bereich Berichte.",
                "Beobachten Sie die Statusanzeige in der Berichtshistorie-Tabelle.",
                "Warten Sie, während der Status 'In Warteschlange' oder 'Wird generiert' signalisiert, dass die KI-Synthese arbeitet.",
                "Sobald 'Abgeschlossen' erscheint, klicken Sie auf den Eintrag, um die Vorschau oder den PDF-Download zu nutzen.",
            ],
            "what_happens_next": (
                "Mit Erreichen des Status 'Abgeschlossen' werden Dokumentennummer, Dateiname, Zeitstempel und SHA-256-Prüfsumme "
                "dauerhaft hinterlegt. Die Online-Vorschau und die Download-Funktionen stehen sofort zur Verfügung."
            ),
            "important_notes": [
                "'In Warteschlange' bedeutet, dass der Syntheseauftrag registriert wurde und auf die Zuweisung eines Worker-Prozesses wartet.",
                "'Wird generiert' signalisiert die aktive KI-Formulierung des Narrativs und die Erstellung der PDF-Dateistruktur.",
                "Tritt ein unerwarteter Fehler auf, wechselt der Status auf 'Fehlgeschlagen', inklusive Diagnosehinweis in der Tabelle.",
            ],
        },
    })

    # 7. formal-report-failed
    articles_data.append({
        "category": "reports",
        "id": "formal-report-failed",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["formal-report-status", "generate-formal-report", "formal-report-prerequisites"],
        "en": {
            "title": "Troubleshooting Failed Formal Reports",
            "intents": [
                "report generation failed",
                "troubleshoot failed formal report",
                "retry failed report",
                "report error resolution",
            ],
            "keywords": [
                "failed report",
                "troubleshooting",
                "retry generation",
                "rate limit",
                "timeout",
                "error diagnosis",
            ],
            "prompts": [
                "Why did my formal report generation fail?",
                "How do I retry generating a failed formal report?",
            ],
            "short_answer": (
                "If report generation fails, the status badge turns red and displays Failed. Common causes include temporary LLM provider "
                "rate limits, network timeouts, or missing synthesis data from the source run. You can diagnose the cause and trigger a fresh report."
            ),
            "steps": [
                "Locate the failed report entry in the formal reports table on the Reports screen.",
                "Hover over or click the error indicator to inspect the sanitized error message.",
                "Verify that the source analysis run still has intact score data and content snapshots.",
                "Click Generate Formal Report again to dispatch a new generation request with the same parameters.",
            ],
            "what_happens_next": (
                "A fresh generation task is dispatched to the background worker. Transient network or provider rate limit issues "
                "typically resolve immediately on the subsequent attempt."
            ),
            "important_notes": [
                "Failed report records remain in the table as an audit log; they do not overwrite previous successful reports.",
                "If the underlying analysis run was corrupt or incomplete, run a new project analysis before regenerating the report.",
                "Copilot cannot resolve external LLM provider outages directly, but it can confirm whether pipeline services are operational.",
            ],
        },
        "de": {
            "title": "Fehlerbehebung bei fehlgeschlagenen Berichten",
            "intents": [
                "Berichterstellung fehlgeschlagen",
                "Prüfbericht Fehler beheben",
                "fehlgeschlagenen Bericht wiederholen",
                "Berichtsprobleme lösen",
            ],
            "keywords": [
                "fehlgeschlagener Bericht",
                "Fehlerbehebung",
                "Generierung wiederholen",
                "Rate-Limit",
                "Zeitüberschreitung",
                "Diagnose",
            ],
            "prompts": [
                "Warum ist die Berichterstellung fehlgeschlagen?",
                "Wie kann ich die Erstellung eines Berichts wiederholen?",
            ],
            "short_answer": (
                "Schlägt eine Berichterstellung fehl, wird der Status auf 'Fehlgeschlagen' gesetzt. Häufige Ursachen sind temporäre "
                "Rate-Limits der KI-Schnittstelle, Verbindungsabbrüche oder unvollständige Synthesedaten des Quelllaufs. Sie können den Vorgang jederzeit neu anstoßen."
            ),
            "steps": [
                "Suchen Sie den fehlgeschlagenen Eintrag in der Tabelle des Berichte-Bereichs.",
                "Bewegen Sie den Mauszeiger über das Fehlersymbol oder öffnen Sie das Protokoll zur Ursachenprüfung.",
                "Stellen Sie sicher, dass der zugrundeliegende Analyselauf valide Score-Daten aufweist.",
                "Klicken Sie erneut auf Formellen Bericht erstellen, um einen neuen Versuch zu starten.",
            ],
            "what_happens_next": (
                "Ein neuer Syntheseauftrag wird an das System übermittelt. Temporäre Verbindungsprobleme oder API-Auslastungen "
                "haben sich beim zweiten Versuch meist bereits normalisiert."
            ),
            "important_notes": [
                "Fehlgeschlagene Berichte bleiben als Protokolleintrag sichtbar und beeinträchtigen frühere erfolgreiche Berichte nicht.",
                "War der Quelllauf unvollständig oder beschädigt, sollte zunächst eine neue Projektanalyse gestartet werden.",
                "Copilot kann keine externen Schnittstellenausfälle beheben, Ihnen aber bestätigen, ob die Pipeline regulär erreichbar ist.",
            ],
        },
    })

    # 8. formal-report-history
    articles_data.append({
        "category": "reports",
        "id": "formal-report-history",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["download-formal-report", "formal-report-preview", "reports-overview"],
        "en": {
            "title": "Formal Report Archive and History",
            "intents": [
                "view report history",
                "access past formal reports",
                "find archived reports",
                "immutable report versions",
            ],
            "keywords": [
                "report history",
                "archive",
                "document number",
                "immutable records",
                "audit trail",
                "past versions",
            ],
            "prompts": [
                "Where are previously generated formal reports stored?",
                "Can old formal reports be overwritten or lost?",
            ],
            "short_answer": (
                "The Formal Report Archive provides a permanent, chronological record of every formal audit report generated for "
                "your project. Because reports are strictly immutable, past audits can never be overwritten, altered, or lost."
            ),
            "steps": [
                "Open the Reports view in your project.",
                "Scroll to the Formal Reports Archive table below the generation controls.",
                "Browse through past reports sorted chronologically by generation timestamp.",
                "Check the Document Number, Archive Version, Language, and SHA-256 verification hash.",
                "Click on any report row to open its preview or download the exact historical PDF.",
            ],
            "what_happens_next": (
                "Opening an archived report restores the exact audit state and AI narrative as it existed on the day of generation, "
                "allowing university leadership to demonstrate longitudinal improvements over time."
            ),
            "important_notes": [
                "Archived reports remain intact even if subsequent website re-analyses yield different scores.",
                "Each archive row displays its source pipeline run ID, linking the report directly to underlying crawl snapshots.",
                "Reports cannot be manually modified, preserving complete compliance and auditing integrity.",
            ],
        },
        "de": {
            "title": "Archiv und Historie formeller Berichte",
            "intents": [
                "Berichtshistorie anzeigen",
                "frühere Prüfberichte aufrufen",
                "archivierte Berichte finden",
                "unveränderliche Berichtsversionen",
            ],
            "keywords": [
                "Berichtshistorie",
                "Archiv",
                "Dokumentennummer",
                "unveränderliche Einträge",
                "Versionsverlauf",
                "Prüfpfad",
            ],
            "prompts": [
                "Wo werden früher erstellte Berichte gespeichert?",
                "Können alte Prüfberichte überschrieben werden oder verloren gehen?",
            ],
            "short_answer": (
                "Das Archiv formeller Berichte bietet eine lückenlose, chronologische Dokumentation aller für Ihr Projekt erstellten "
                "Prüfberichte. Da Berichte unveränderlich gespeichert werden, können historische Versionen weder überschrieben noch gelöscht werden."
            ),
            "steps": [
                "Öffnen Sie den Reiter Berichte in Ihrem Projekt.",
                "Navigieren Sie zur Tabelle des Berichte-Archivs unterhalb der Erstellungskarte.",
                "Prüfen Sie die Liste der Berichte, sortiert nach Erstellungsdatum.",
                "Vergleichen Sie Dokumentennummer, Archivversion, Sprache und SHA-256-Prüfsumme.",
                "Klicken Sie auf eine Zeile, um die damalige Vorschau zu laden oder das Original-PDF herunterzuladen.",
            ],
            "what_happens_next": (
                "Beim Öffnen eines archivierten Berichts sehen Sie exakt den Evaluierungsstand und das Narrativ zum Erstellungszeitpunkt. "
                "Damit können Sie Optimierungserfolge gegenüber Gremien und Dekanaten revisionssicher nachweisen."
            ),
            "important_notes": [
                "Archivierte Berichte bleiben unverändert erhalten, selbst wenn spätere Analysen neue Scores liefern.",
                "Jeder Archiveintrag verweist auf die UUID des zugrundeliegenden Pipeline-Laufs und die damaligen Snapshots.",
                "Nachträgliche manuelle Bearbeitungen sind ausgeschlossen, was höchste Nachvollziehbarkeit gewährleistet.",
            ],
        },
    })

    # 9. formal-report-preview
    articles_data.append({
        "category": "reports",
        "id": "formal-report-preview",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["download-formal-report", "formal-report-history", "formal-report-language"],
        "en": {
            "title": "In-Browser Formal Report Preview",
            "intents": [
                "preview formal report",
                "view report in browser",
                "inspect formal audit narrative",
                "online report preview",
            ],
            "keywords": [
                "preview",
                "browser viewer",
                "narrative",
                "score radar",
                "evidence excerpts",
                "formal report",
            ],
            "prompts": [
                "How do I preview a formal report without downloading it?",
                "What details are shown in the formal report preview?",
            ],
            "short_answer": (
                "GEOlyse includes an integrated in-browser preview that lets you review formal audit reports immediately without "
                "downloading a PDF. The preview presents the executive summary, score radar, criteria breakdowns, evidence quotes, and action items."
            ),
            "steps": [
                "Navigate to the Reports screen in your project.",
                "Click on any completed report in the archive table or on the latest report card.",
                "The in-browser report viewer loads the formatted audit document.",
                "Use the section navigation tabs to jump between Executive Summary, Criteria Scores, Page Evidence, and Recommendations.",
            ],
            "what_happens_next": (
                "You can review the entire narrative, inspect individual criterion scores across Coverage, Evidence, Coherence, Clarity, "
                "Authority, and Citation, and verify whether recommendations are actionable before sharing the PDF."
            ),
            "important_notes": [
                "The preview renders the exact layout, structure, and text that appears in the downloadable PDF deliverable.",
                "Original evidence citations include verified quotes extracted directly from crawled website pages and academic PDFs.",
                "You can trigger the PDF download directly from within the preview toolbar at any time.",
            ],
        },
        "de": {
            "title": "In-Browser-Vorschau formeller Berichte",
            "intents": [
                "Berichtsvorschau öffnen",
                "Prüfbericht im Browser ansehen",
                "Audit-Narrativ prüfen",
                "Online-Berichtsansicht",
            ],
            "keywords": [
                "Vorschau",
                "Browser-Ansicht",
                "Narrativ",
                "Kriterien-Radar",
                "Belege",
                "Prüfbericht",
            ],
            "prompts": [
                "Wie kann ich einen Prüfbericht ohne Download einsehen?",
                "Welche Inhalte zeigt die Berichtsvorschau im Browser?",
            ],
            "short_answer": (
                "GEOlyse bietet eine interaktive In-Browser-Vorschau, mit der Sie formelle Berichte direkt im System prüfen können, "
                "ohne ein PDF herunterladen zu müssen. Sie zeigt Management-Zusammenfassung, Score-Diagramme, Kriterienbewertungen und Belege."
            ),
            "steps": [
                "Öffnen Sie den Reiter Berichte in Ihrem Projekt.",
                "Klicken Sie auf einen fertigen Bericht in der Tabelle oder auf der Übersichtskarte.",
                "Die Vorschau-Ansicht lädt das vollständige Prüfdokument im Browser.",
                "Nutzen Sie die Abschnittsnavigation, um zwischen Zusammenfassung, Kriterien-Scores, Belegen und Empfehlungen zu wechseln.",
            ],
            "what_happens_next": (
                "Sie können das gesamte Narrativ lesen, Score-Werte der sechs Kriterien analysieren und Belegzitate verifizieren, "
                "bevor Sie den Bericht an Fakultätsgremien oder Marketing-Verantwortliche weitergeben."
            ),
            "important_notes": [
                "Die Online-Vorschau entspricht inhaltlich und strukturell exakt dem späteren druckreifen PDF-Dokument.",
                "Belegstellen enthalten authentische Originalzitate, die direkt aus den gecrawlten Seiten und PDFs extrahiert wurden.",
                "Über die Symbolleiste der Vorschau können Sie das PDF jederzeit mit einem Klick exportieren.",
            ],
        },
    })

    # 10. download-formal-report
    articles_data.append({
        "category": "reports",
        "id": "download-formal-report",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["formal-report-preview", "formal-report-history", "export-report-data"],
        "en": {
            "title": "Downloading Formal Reports as PDF",
            "intents": [
                "download formal report pdf",
                "save audit report pdf",
                "export formal report",
                "download audit document",
            ],
            "keywords": [
                "download pdf",
                "formal report",
                "sha256 hash",
                "executive deliverable",
                "publication ready",
                "document export",
            ],
            "prompts": [
                "How do I download the formal audit report as a PDF?",
                "Is the generated PDF cryptographically verifiable?",
            ],
            "short_answer": (
                "You can download any completed formal report as a publication-grade PDF directly from the Reports screen or preview. "
                "The PDF includes institutional headers, criteria charts, evidence citations, and a tamper-evident SHA-256 integrity hash."
            ),
            "steps": [
                "Go to the Reports section of your project.",
                "Locate the desired report in the archive list or open its in-browser preview.",
                "Click the Download PDF button.",
                "The browser downloads the PDF file, named with the project slug, document number, and generation date.",
            ],
            "what_happens_next": (
                "You receive a self-contained PDF document formatted for formal committee distribution. The document includes "
                "the official GEOlyse score seal, criteria radar, page-level evidence, and prioritized task recommendations."
            ),
            "important_notes": [
                "Each generated PDF is stamped with a unique SHA-256 hash printed in the footer for verification.",
                "The PDF binary is permanently stored in the GEOlyse database and will be identical on every download.",
                "No external internet connection is required by stakeholders to open or view the exported PDF.",
            ],
        },
        "de": {
            "title": "Formelle Berichte als PDF herunterladen",
            "intents": [
                "Bericht als PDF herunterladen",
                "Prüfbericht speichern",
                "formellen Bericht exportieren",
                "Audit-Dokument downloaden",
            ],
            "keywords": [
                "PDF herunterladen",
                "formeller Bericht",
                "SHA256-Hash",
                "Management-Dokument",
                "Druckversion",
                "Dokumentenexport",
            ],
            "prompts": [
                "Wie lade ich den Prüfbericht als PDF herunter?",
                "Ist das generierte PDF kryptografisch verifizierbar?",
            ],
            "short_answer": (
                "Sie können jeden fertiggestellten Prüfbericht direkt aus der Berichtsübersicht oder Vorschau als druckreifes PDF-Dokument "
                "herunterladen. Das Dokument enthält ein offizielles Deckblatt, Kriterien-Radare, Belegnachweise mit Originalzitaten und "
                "eine kryptografische SHA-256-Prüfsumme zur revisionssicheren Verifizierung."
            ),
            "steps": [
                "Öffnen Sie den Reiter Berichte innerhalb Ihres Projekts.",
                "Wählen Sie den gewünschten Bericht im Archiv oder öffnen Sie zunächst die In-Browser-Vorschau.",
                "Klicken Sie auf den Button PDF herunterladen in der Aktionsleiste.",
                "Der Browser speichert die PDF-Datei mit Projektkürzel, Dokumentennummer und Erstellungsdatum auf Ihrem Computer.",
                "Prüfen Sie das heruntergeladene Dokument zur internen Weitergabe an Hochschulgremien oder Web-Redaktionen.",
            ],
            "what_happens_next": (
                "Sie erhalten ein vollständiges, druckreifes PDF-Dokument für Hochschulleitung, Dekanat und Marketing. Es enthält das offizielle "
                "GEOlyse-Prüfsiegel, Score-Grafiken aller sechs kanonischen Kriterien sowie priorisierte Optimierungsmaßnahmen mit Handlungsanweisungen."
            ),
            "important_notes": [
                "Jedes PDF ist mit einer individuellen SHA-256-Prüfsumme versehen, die im Fußbereich zur Echtheitsprüfung abgedruckt ist.",
                "Die PDF-Binärdatei wird unveränderlich in der GEOlyse-Datenbank archiviert und bleibt bei jedem Download identisch.",
                "Empfänger benötigen keine aktive GEOlyse-Verbindung oder Benutzeranmeldung, um das heruntergeladene PDF anzuzeigen.",
                "Der Dokumentenexport eignet sich optimal für Akkreditierungsberichte und strategische Mittelanträge.",
            ],
        },
    })

    # 11. export-report-data
    articles_data.append({
        "category": "reports",
        "id": "export-report-data",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["reports-overview", "download-formal-report", "share-results"],
        "en": {
            "title": "Exporting Audit Data (CSV and JSON)",
            "intents": [
                "export raw audit data",
                "download csv score data",
                "export json findings",
                "extract project evaluation data",
            ],
            "keywords": [
                "export data",
                "csv export",
                "json export",
                "raw scores",
                "page findings",
                "data extraction",
            ],
            "prompts": [
                "How can I export audit data to Excel or CSV?",
                "What data formats are available for exporting results?",
            ],
            "short_answer": (
                "GEOlyse enables you to export structured audit data in CSV and JSON formats from the Reports area. "
                "Exports include overall scores, criteria metrics across all six canonical criteria, page findings, and recommendation tasks."
            ),
            "steps": [
                "Navigate to the Reports screen in your project.",
                "Scroll to the Data Exports section.",
                "Choose your desired export type: Score Summary (CSV), Page Findings (CSV), or Complete Run Snapshot (JSON).",
                "Click the Export button to immediately download the generated data file.",
            ],
            "what_happens_next": (
                "The exported CSV file can be opened directly in Microsoft Excel, Google Sheets, or business intelligence tools. "
                "JSON exports contain the complete structured evaluation graph for automated processing or archival."
            ),
            "important_notes": [
                "CSV exports are formatted with UTF-8 encoding to preserve special characters and German umlauts.",
                "Exports reflect the findings of the latest completed analysis run unless a historical run is explicitly selected.",
                "Exported files contain no sensitive credentials or authentication tokens.",
            ],
        },
        "de": {
            "title": "Audit-Daten exportieren (CSV und JSON)",
            "intents": [
                "Rohdaten exportieren",
                "CSV-Score-Daten herunterladen",
                "JSON-Befunde exportieren",
                "Evaluationsdaten ausleiten",
            ],
            "keywords": [
                "Daten exportieren",
                "CSV-Export",
                "JSON-Export",
                "Rohdaten",
                "Seitenbefunde",
                "Datenanalyse",
            ],
            "prompts": [
                "Wie kann ich Audit-Daten als CSV oder Excel exportieren?",
                "Welche Dateiformate stehen für Datenexporte bereit?",
            ],
            "short_answer": (
                "GEOlyse ermöglicht den flexiblen Export strukturierter Audit-Daten in den Standardformaten CSV und JSON über den Bereich Berichte. "
                "Die exportierten Datensätze umfassen Gesamt-Scores, Teilwerte aller sechs kanonischen Kriterien, detaillierte Seitenbefunde "
                "sowie priorisierte Aufgabenempfehlungen für externe Analysen."
            ),
            "steps": [
                "Navigieren Sie zum Bereich Berichte Ihres Projekts in der oberen Navigationsleiste.",
                "Scrollen Sie nach unten zum Abschnitt Datenexporte.",
                "Wählen Sie den gewünschten Exporttyp: Score-Zusammenfassung (CSV), Seitenbefunde (CSV) oder Vollständiger Snapshot (JSON).",
                "Klicken Sie auf die Schaltfläche Exportieren, um die generierte Datei direkt im Browser herunterzuladen.",
                "Öffnen Sie die Datei in Tabellenkalkulationen oder importieren Sie die Daten in Ihr universitäres Reporting.",
            ],
            "what_happens_next": (
                "Die heruntergeladene CSV-Datei kann unmittelbar in Microsoft Excel, Google Sheets oder universitären BI-Werkzeugen weiterverarbeitet werden. "
                "JSON-Exporte bieten den vollständigen semantischen Auswertungsbaum samt Belegzitaten für automatisierte Auswertungen und Archivierung."
            ),
            "important_notes": [
                "CSV-Dateien sind standardmäßig mit UTF-8-Zeichenkodierung formatiert, um deutsche Umlaute fehlerfrei darzustellen.",
                "Die Exporte beziehen sich auf den jüngsten abgeschlossenen Analyselauf, sofern kein älterer Lauf gewählt wurde.",
                "Exportierte Dateien enthalten keinerlei Passwörter, Sitzungstoken oder vertrauliche API-Schlüssel.",
                "Exportdaten erleichtern die Übergabe technischer Befunde an externe Webagenturen und IT-Dienstleister.",
            ],
        },
    })

    # 12. share-results
    articles_data.append({
        "category": "reports",
        "id": "share-results",
        "actions": ["open_reports"],
        "contexts": ["projects", "reports"],
        "related": ["export-report-data", "download-formal-report", "reports-overview"],
        "en": {
            "title": "Sharing Audit Findings with Stakeholders",
            "intents": [
                "share audit results",
                "distribute formal report",
                "present findings to leadership",
                "collaborate on geo scores",
            ],
            "keywords": [
                "share results",
                "stakeholders",
                "executive briefing",
                "pdf distribution",
                "leadership presentation",
                "collaboration",
            ],
            "prompts": [
                "What is the recommended way to share GEOlyse findings?",
                "Can external team members read formal reports?",
            ],
            "short_answer": (
                "The recommended way to share GEOlyse audit findings is by exporting the official formal report PDF or relevant "
                "CSV summaries. Because GEOlyse uses a single-admin authentication model, stakeholders review exported deliverables "
                "rather than accessing internal admin accounts."
            ),
            "steps": [
                "Generate a formal report in the appropriate language (English or German) from the Reports screen.",
                "Download the publication-ready PDF deliverable to your workstation.",
                "Attach the PDF to executive briefings, committee packets, or faculty board presentations.",
                "Optionally, export the CSV recommendation list to share prioritized tasks with your web content team.",
            ],
            "what_happens_next": (
                "Faculty members and marketing colleagues receive a self-contained, professional document that clearly articulates "
                "how search engines perceive degree programs, backed by evidence citations and priority action items."
            ),
            "important_notes": [
                "GEOlyse is single-tenant and does not use individual user logins or guest viewer links.",
                "The PDF includes standalone context, methodology explanations, and the six canonical criteria definitions.",
                "Always share the full PDF to ensure that the document number and SHA-256 verification seal remain verifiable.",
            ],
        },
        "de": {
            "title": "Prüfungsergebnisse mit Stakeholdern teilen",
            "intents": [
                "Auditergebnisse teilen",
                "Prüfbericht verteilen",
                "Ergebnisse präsentieren",
                "Ergebnisweitergabe",
            ],
            "keywords": [
                "Ergebnisse teilen",
                "Stakeholder",
                "Management-Präsentation",
                "PDF-Weitergabe",
                "Hochschulleitung",
                "Zusammenarbeit",
            ],
            "prompts": [
                "Wie teile ich GEOlyse-Ergebnisse am besten mit der Fakultät?",
                "Können externe Kollegen die Prüfberichte einsehen?",
            ],
            "short_answer": (
                "Der empfohlene Weg zur Weitergabe von Prüfungsergebnissen ist der Export des formellen PDF-Berichts oder strukturierter "
                "CSV-Listen. Da GEOlyse ein Single-Admin-Modell nutzt, erhalten Gremien und Redaktionen fertige Berichte statt Benutzerkonten."
            ),
            "steps": [
                "Erstellen Sie im Bereich Berichte einen formellen Bericht in der gewünschten Sprache (Deutsch oder Englisch).",
                "Laden Sie das fertige PDF-Dokument auf Ihren Arbeitsplatzrechner herunter.",
                "Fügen Sie das PDF Sitzungsunterlagen für Dekanat, Hochschulleitung oder Web-Gremien bei.",
                "Exportieren Sie bei Bedarf die CSV-Aufgabenliste zur direkten Aufgabenverteilung an das Redaktionsteam.",
            ],
            "what_happens_next": (
                "Stakeholder erhalten ein in sich geschlossenes, professionelles Dokument, das die Sichtbarkeit in KI-Suchmaschinen "
                "verständlich aufzeigt, belegt durch Originalzitate und priorisierte Handlungsschritte."
            ),
            "important_notes": [
                "GEOlyse verfügt über ein Single-Admin-System und bietet keine rollenbasierten Gastzugänge an.",
                "Das PDF enthält eine eigenständige Methodik-Beschreibung und erläutert alle sechs Bewertungskriterien.",
                "Geben Sie stets das vollständige PDF weiter, damit Dokumentennummer und SHA-256-Prüfsiegel prüfbar bleiben.",
            ],
        },
    })

    # 13. dashboard-analytics
    articles_data.append({
        "category": "reports",
        "id": "dashboard-analytics",
        "actions": ["open_reports", "open_geo_score"],
        "contexts": ["projects", "reports"],
        "related": ["project-score-history", "reports-overview", "benchmark-analytics"],
        "en": {
            "title": "Report and Dashboard Analytics",
            "intents": [
                "view dashboard analytics",
                "customize report widgets",
                "analyze score distributions",
                "configure analytics cards",
            ],
            "keywords": [
                "analytics",
                "customizable dashboard",
                "widgets",
                "score distribution",
                "radar chart",
                "localStorage layout",
            ],
            "prompts": [
                "How do I customize the analytics dashboard for a project?",
                "Are customized dashboard widget layouts saved automatically?",
            ],
            "short_answer": (
                "GEOlyse features a customizable analytics dashboard powered by the CustomizableDashboard engine. You can toggle edit mode, "
                "add or remove widgets from the catalog, resize cards in two dimensions, drag and drop elements, and persist layouts locally."
            ),
            "steps": [
                "Navigate to the Project Overview or Reports analytics screen.",
                "Click the Edit Layout button in the upper corner to activate dashboard edit mode.",
                "Use the Widget Catalog drawer to add charts such as Criteria Radar, Score Evolution, or Crawl Velocity.",
                "Drag cards to rearrange positions and grab card corners to resize widgets in two dimensions.",
                "Click Save Layout to exit edit mode and persist your layout in browser localStorage.",
            ],
            "what_happens_next": (
                "Your tailored layout renders immediately and remains active whenever you revisit this project in your current browser. "
                "Widgets dynamically refresh with metrics from the latest completed analysis run."
            ),
            "important_notes": [
                "Dashboard customization uses browser localStorage; different browsers or cleared storage will revert to the default layout.",
                "Available widgets include the Six Canonical Criteria Radar, Page Score Distribution, and Recommendation Progress.",
                "Clicking Reset to Default restores the standard institutional layout at any time.",
            ],
        },
        "de": {
            "title": "Berichts- und Dashboard-Analysen",
            "intents": [
                "Dashboard-Analysen aufrufen",
                "Berichtswidgets anpassen",
                "Score-Verteilungen analysieren",
                "Analysekarten konfigurieren",
            ],
            "keywords": [
                "Analysen",
                "anpassbares Dashboard",
                "Widgets",
                "Score-Verteilung",
                "Netzdiagramm",
                "Layout-Speicherung",
            ],
            "prompts": [
                "Wie passe ich das Analyse-Dashboard für ein Projekt an?",
                "Werden angepasste Widget-Layouts automatisch gespeichert?",
            ],
            "short_answer": (
                "GEOlyse bietet ein anpassbares Analyse-Dashboard auf Basis der CustomizableDashboard-Komponente. Sie können den "
                "Bearbeitungsmodus aktivieren, Widgets hinzufügen oder entfernen, Karten zweidimensional skalieren und Layouts speichern."
            ),
            "steps": [
                "Öffnen Sie die Projektübersicht oder die Analysen im Berichte-Bereich.",
                "Klicken Sie oben auf Layout bearbeiten, um den Dashboard-Editor zu aktivieren.",
                "Öffnen Sie den Widget-Katalog, um Diagramme wie Kriterien-Radar, Score-Verlauf oder Crawl-Geschwindigkeit einzufügen.",
                "Verschieben Sie Karten per Drag-and-Drop und ziehen Sie an den Ecken, um die Kartengröße 2D anzupassen.",
                "Klicken Sie auf Layout speichern, um den Bearbeitungsmodus zu beenden und das Layout im localStorage zu sichern.",
            ],
            "what_happens_next": (
                "Ihr individuelles Dashboard wird sofort geladen und bleibt bei jedem erneuten Aufruf im selben Browser erhalten. "
                "Die Widgets aktualisieren ihre Messwerte bei jedem neuen Analyselauf automatisch."
            ),
            "important_notes": [
                "Die Speicherung erfolgt im lokalen Browserspeicher (localStorage); ein Browserwechsel lädt das Standardlayout.",
                "Zu den Kernwidgets gehören das Kriterien-Radar der sechs Kriterien, Seitenbewertungsverteilungen und Maßnahmen-Fortschritte.",
                "Über die Schaltfläche Auf Standard zurücksetzen können Sie die ursprüngliche Anordnung jederzeit wiederherstellen.",
            ],
        },
    })

    # 14. project-score-history
    articles_data.append({
        "category": "reports",
        "id": "project-score-history",
        "actions": ["open_reports", "open_geo_score"],
        "contexts": ["projects", "reports"],
        "related": ["dashboard-analytics", "reports-overview", "benchmark-score-comparison"],
        "en": {
            "title": "Project Score History and Trends",
            "intents": [
                "track score history",
                "view score progression",
                "historical geo score trend",
                "compare analysis run scores",
            ],
            "keywords": [
                "score history",
                "trends",
                "historical progression",
                "audit runs",
                "canonical criteria",
                "score curve",
            ],
            "prompts": [
                "How can I track GEO score changes over time?",
                "Where do I see if my website optimizations improved the score?",
            ],
            "short_answer": (
                "The Project Score History visualizes how your website's overall GEO score and individual criteria metrics develop "
                "across sequential analysis runs. It provides empirical proof of whether content optimizations improved visibility."
            ),
            "steps": [
                "Navigate to the GEO Score screen or Reports analytics in your project.",
                "Locate the Score Evolution trend graph.",
                "Hover over data points to view the overall score and criteria breakdown for each historical run date.",
                "Toggle individual criteria (such as Coverage or Authority) to isolate specific progression curves.",
            ],
            "what_happens_next": (
                "The trend curve illustrates the impact of implemented recommendations. Significant jumps correlate with completed "
                "analysis runs that detected added evidence citations, improved structure, or clearer program details."
            ),
            "important_notes": [
                "Score history points are recorded exclusively upon the successful completion of the pipeline synthesis stage.",
                "Failed or cancelled analysis runs are excluded from the progression curve to ensure statistical validity.",
                "Comparing historical curves helps faculty teams assess whether content updates resonated with generative search engines.",
            ],
        },
        "de": {
            "title": "Projekt-Score-Historie und Trends",
            "intents": [
                "Score-Verlauf verfolgen",
                "historische Scores ansehen",
                "GEO-Score Entwicklung",
                "Scores früherer Läufe vergleichen",
            ],
            "keywords": [
                "Score-Historie",
                "Trends",
                "zeitlicher Verlauf",
                "Analyseläufe",
                "Kriterienkurve",
                "Score-Entwicklung",
            ],
            "prompts": [
                "Wie kann ich die Entwicklung des GEO-Scores über Zeit verfolgen?",
                "Wo sehe ich, ob Optimierungen den Score verbessert haben?",
            ],
            "short_answer": (
                "Die Projekt-Score-Historie visualisiert die zeitliche Entwicklung Ihres Gesamt-GEO-Scores sowie der sechs "
                "Bewertungskriterien über aufeinanderfolgende Analyseläufe hinweg. Sie belegt objektiv den Erfolg durchgeführter Optimierungen."
            ),
            "steps": [
                "Öffnen Sie den Reiter GEO-Score oder die Analysen im Berichte-Bereich Ihres Projekts.",
                "Suchen Sie das Diagramm zur Score-Entwicklung.",
                "Fahren Sie mit der Maus über die Datenpunkte, um Datum, Gesamtpunktzahl und Kriterienwerte zu prüfen.",
                "Blenden Sie einzelne Kriterien wie Coverage oder Authority ein oder aus, um gezielte Teilverläufe zu analysieren.",
            ],
            "what_happens_next": (
                "Die Verlaufskurve verdeutlicht den Einfluss behobener Empfehlungen. Deutliche Zuwächse spiegeln Analyseläufe wider, "
                "in denen neue Belegnachweise, klarere Modulstrukturen oder verbesserte Studiengangsbeschreibungen erkannt wurden."
            ),
            "important_notes": [
                "Messpunkte werden ausschließlich nach erfolgreichem Abschluss der Synthesestufe eines Laufs aufgezeichnet.",
                "Fehlgeschlagene oder abgebrochene Läufe fließen nicht in die Kurve ein, um Verfälschungen zu verhindern.",
                "Der historische Vergleich hilft Web-Teams zu beurteilen, wie effektiv inhaltliche Anpassungen die KI-Sichtbarkeit stärken.",
            ],
        },
    })

    # =========================================================================
    # BENCHMARKS (19 Topics)
    # =========================================================================

    # 15. benchmarks-overview
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmarks-overview",
        "actions": ["open_benchmarks", "open_create_benchmark"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-cluster", "create-benchmark-cluster", "benchmark-rankings"],
        "en": {
            "title": "Benchmark Clusters Overview",
            "intents": [
                "what are benchmark clusters",
                "overview of benchmarks",
                "compare universities geo scores",
                "competitive benchmarking",
            ],
            "keywords": [
                "benchmarks",
                "clusters",
                "competitive analysis",
                "peer comparison",
                "rankings",
                "universities",
            ],
            "prompts": [
                "What is a benchmark cluster in GEOlyse?",
                "How do benchmarks help universities optimize for AI engines?",
            ],
            "short_answer": (
                "Benchmark Clusters in GEOlyse enable comparative audits across peer higher-education institutions. By grouping your "
                "primary project with competitor universities, you can analyze competitive rankings, contrast criteria scores, and "
                "evaluate study program visibility in generative search."
            ),
            "steps": [
                "Click Benchmarks in the main platform navigation sidebar.",
                "Browse the list of active benchmark clusters and preset templates.",
                "Click on any cluster to view the comparative dashboard, leaderboards, and curriculum matrices.",
                "Use Create Benchmark Cluster to instantiate a new peer comparison group.",
            ],
            "what_happens_next": (
                "The benchmark overview displays comparative score cards, ranking positions across the six canonical criteria, "
                "and aggregate crawl statistics across all member institutions within the selected peer group."
            ),
            "important_notes": [
                "Clusters designate one primary institution while treating other member projects as competitor references.",
                "Each cluster operates with its own member-specific crawl paths and URL limits without mutating member projects.",
                "Deleting a benchmark cluster removes only the comparative grouping; member projects are never deleted.",
            ],
        },
        "de": {
            "title": "Benchmark-Cluster im Überblick",
            "intents": [
                "Was sind Benchmark-Cluster",
                "Übersicht Benchmarks",
                "Hochschul-GEO-Scores vergleichen",
                "Wettbewerbsanalyse",
            ],
            "keywords": [
                "Benchmarks",
                "Cluster",
                "Wettbewerbsanalyse",
                "Peer-Vergleich",
                "Ranglisten",
                "Hochschulen",
            ],
            "prompts": [
                "Was ist ein Benchmark-Cluster in GEOlyse?",
                "Wie helfen Benchmarks bei der KI-Suchmaschinen-Optimierung?",
            ],
            "short_answer": (
                "Benchmark-Cluster in GEOlyse ermöglichen vergleichende Audits zwischen Hochschulen und Fakultäten. Durch die "
                "Gruppierung Ihrer Primäreinrichtung mit Mitbewerbern können Sie Ranglisten analysieren, Kriterien-Scores gegenüberstellen "
                "und die Sichtbarkeit von Studienangeboten in generativen Suchmaschinen vergleichen."
            ),
            "steps": [
                "Klicken Sie in der Hauptnavigation auf den Bereich Benchmarks.",
                "Überblicken Sie die Liste der vorhandenen Benchmark-Cluster und Vorlagen.",
                "Wählen Sie einen Cluster aus, um das Vergleichs-Dashboard, Bestenlisten und Curriculum-Matrizen zu öffnen.",
                "Klicken Sie auf Benchmark erstellen, um eine neue Vergleichsgruppe einzurichten.",
            ],
            "what_happens_next": (
                "Die Benchmark-Übersicht präsentiert vergleichende Score-Karten, Platzierungen anhand der sechs kanonischen Kriterien "
                "sowie aggregierte Crawl-Statistiken aller teilnehmenden Hochschulen des Clusters."
            ),
            "important_notes": [
                "Ein Cluster definiert genau eine Primäreinrichtung und vergleicht diese mit ausgewählten Mitbewerbern.",
                "Jedes Mitglied kann im Cluster eigene Crawl-Pfade und Limits nutzen, ohne das Hauptprojekt zu verändern.",
                "Das Löschen eines Benchmark-Clusters entfernt nur die Gruppierung; die eigentlichen Mitgliedsprojekte bleiben stets vollständig erhalten.",
            ],
        },
    })

    # 16. benchmark-cluster
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-cluster",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmarks-overview", "create-benchmark-cluster", "benchmark-vs-project"],
        "en": {
            "title": "Understanding Benchmark Clusters",
            "intents": [
                "benchmark cluster concept",
                "how benchmark clusters work",
                "primary vs competitor roles",
                "multi-project comparisons",
            ],
            "keywords": [
                "cluster structure",
                "primary institution",
                "competitor projects",
                "discipline",
                "crawl overrides",
                "grouping",
            ],
            "prompts": [
                "What is the difference between primary and competitor members in a cluster?",
                "How do benchmark clusters organize comparative audits?",
            ],
            "short_answer": (
                "A Benchmark Cluster is an organizational grouping that associates multiple university projects around a shared academic "
                "discipline (such as Computer Science or Business Informatics). It assigns roles, defines comparative crawl baselines, "
                "and synthesizes competitive intelligence."
            ),
            "steps": [
                "Open any benchmark cluster from the Benchmarks screen.",
                "Review the cluster header showing the title, discipline, and member count.",
                "Inspect the member list to identify which project holds the Primary role versus Competitor roles.",
                "Check the member order and configured crawl paths for each institution.",
            ],
            "what_happens_next": (
                "The primary institution serves as the focal point for competitive gap analysis. Charts and tables contrast the "
                "primary institution's performance directly against competitor averages and top-ranking peers."
            ),
            "important_notes": [
                "A single project can participate in multiple benchmark clusters with entirely different faculty scopes in each.",
                "Cluster membership settings are fully isolated and never alter the base project's global settings.",
                "Deleting a cluster deletes only the grouping and membership associations; member project records remain untouched.",
            ],
        },
        "de": {
            "title": "Aufbau und Funktion von Benchmark-Clustern",
            "intents": [
                "Benchmark-Cluster Konzept",
                "Funktionsweise Benchmark-Cluster",
                "Primär- versus Mitbewerber-Rolle",
                "Mehrprojekt-Vergleich",
            ],
            "keywords": [
                "Cluster-Struktur",
                "Primäreinrichtung",
                "Mitbewerber-Projekte",
                "Fachdisziplin",
                "Crawl-Overrides",
                "Gruppierung",
            ],
            "prompts": [
                "Was unterscheidet Primär- und Mitbewerber-Mitglieder in einem Cluster?",
                "Wie organisieren Benchmark-Cluster vergleichende Audits?",
            ],
            "short_answer": (
                "Ein Benchmark-Cluster ist eine logische Gruppierung mehrerer Hochschulprojekte rund um eine gemeinsame Fachdisziplin "
                "(z. B. Informatik oder Wirtschaftsinformatik). Er weist Rollen zu, legt vergleichende Crawl-Grenzen fest und liefert strategische Wettbewerbsanalysen."
            ),
            "steps": [
                "Öffnen Sie einen bestehenden Benchmark-Cluster in der Übersicht.",
                "Prüfen Sie den Kopfbereich mit Clusternamen, Disziplin und Mitgliederzahl.",
                "Sehen Sie sich die Mitgliederliste an, um zu erkennen, welches Projekt als 'Primär' und welche als 'Mitbewerber' agieren.",
                "Überprüfen Sie die hinterlegten Crawl-Pfade der einzelnen Einrichtungen.",
            ],
            "what_happens_next": (
                "Die Primäreinrichtung dient als zentraler Bezugspunkt der Wettbewerbsanalyse. Alle Diagramme und Auswertungen stellen "
                "die Werte der Primärhochschule den Mitbewerbern und dem Spitzenfeld direkt gegenüber."
            ),
            "important_notes": [
                "Ein Projekt kann Mitglied in mehreren Clustern sein und dabei jeweils völlig unterschiedliche Fakultätspfade untersuchen.",
                "Mitgliedseinstellungen im Cluster sind isoliert und wirken sich niemals auf die globalen Projekteinstellungen aus.",
                "Das Löschen eines Clusters entfernt ausschließlich die Verknüpfung; die zugrundeliegenden Projekte bleiben vollständig unberührt.",
            ],
        },
    })

    # 17. create-benchmark-cluster
    articles_data.append({
        "category": "benchmarks",
        "id": "create-benchmark-cluster",
        "actions": ["open_create_benchmark", "open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-presets", "custom-benchmark", "add-project-to-benchmark"],
        "en": {
            "title": "Creating a Benchmark Cluster",
            "intents": [
                "create new benchmark cluster",
                "start comparative benchmark",
                "set up benchmark group",
                "add benchmark",
            ],
            "keywords": [
                "create benchmark",
                "new cluster",
                "discipline",
                "preset selection",
                "custom cluster",
                "cluster setup",
            ],
            "prompts": [
                "How do I create a new benchmark cluster?",
                "Can I use a preset when creating a benchmark cluster?",
            ],
            "short_answer": (
                "You create a benchmark cluster from the Benchmarks screen by clicking Create Benchmark. You can choose between "
                "instantiating a pre-configured template preset or configuring a custom comparison group with your own chosen members."
            ),
            "steps": [
                "Navigate to Benchmarks and click the Create Benchmark button in the header.",
                "Choose your creation method: Select a Preset Template or start a Custom Benchmark.",
                "Enter a clear cluster title and optional description explaining the comparative scope.",
                "Select the academic discipline (such as Computer Science, Business Informatics, or Applied Sciences).",
                "Click Save and Continue to finalize creation and access the cluster settings.",
            ],
            "what_happens_next": (
                "The cluster record is created and stored in the database. If you used a preset, member universities are populated "
                "automatically with recommended path prefixes. If you created a custom cluster, you proceed to add member projects."
            ),
            "important_notes": [
                "Presets provide pre-verified domain lists for German universities of applied sciences and regional tech alliances.",
                "Cluster creation requires only standard authenticated access under GEOlyse's single-admin model.",
                "You can update the cluster name, discipline, or description at any point in the cluster settings.",
            ],
        },
        "de": {
            "title": "Benchmark-Cluster erstellen",
            "intents": [
                "neuen Benchmark-Cluster anlegen",
                "vergleichenden Benchmark starten",
                "Benchmark-Gruppe einrichten",
                "Cluster erstellen",
            ],
            "keywords": [
                "Benchmark erstellen",
                "neuer Cluster",
                "Fachdisziplin",
                "Vorlagenauswahl",
                "eigener Cluster",
                "Cluster-Einrichtung",
            ],
            "prompts": [
                "Wie erstelle ich einen neuen Benchmark-Cluster?",
                "Kann ich beim Erstellen eine Vorlage verwenden?",
            ],
            "short_answer": (
                "Sie erstellen einen Benchmark-Cluster über die Schaltfläche 'Benchmark erstellen' in der Benchmark-Übersicht. "
                "Dabei können Sie zwischen bewährten Vorlagen (Presets) oder einer individuellen Konfiguration mit frei gewählten Mitgliedern wählen."
            ),
            "steps": [
                "Wechseln Sie zu Benchmarks und klicken Sie oben rechts auf Benchmark erstellen.",
                "Wählen Sie den gewünschten Modus: Vorlage verwenden (Preset) oder Individuellen Benchmark anlegen.",
                "Geben Sie einen aussagekräftigen Namen sowie eine Beschreibung für den Vergleichszweck ein.",
                "Wählen Sie die Fachdisziplin (z. B. Informatik, Wirtschaftsinformatik oder Ingenieurwissenschaften).",
                "Klicken Sie auf Speichern und fortfahren, um den Cluster anzulegen und zur Mitgliederverwaltung zu gelangen.",
            ],
            "what_happens_next": (
                "Der Cluster wird in der Datenbank angelegt. Bei Wahl einer Vorlage werden die Hochschulen samt Pfadpräfixen "
                "automatisch vorbefüllt. Bei einem eigenen Cluster können Sie nun Ihre gewünschten Projekte zuweisen."
            ),
            "important_notes": [
                "Vorlagen enthalten bereits geprüfte URL-Pfade für bayerische Hochschulen und technische Universitäten.",
                "Die Erstellung erfordert lediglich eine normale Anmeldung im Single-Admin-System von GEOlyse.",
                "Name, Beschreibung und Disziplin können später jederzeit in den Einstellungen angepasst werden.",
            ],
        },
    })

    # 18. benchmark-presets
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-presets",
        "actions": ["open_create_benchmark", "open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["create-benchmark-cluster", "custom-benchmark", "benchmarks-overview"],
        "en": {
            "title": "Using Benchmark Presets",
            "intents": [
                "use benchmark preset",
                "built-in benchmark templates",
                "bavaria cs benchmark preset",
                "preconfigured university comparisons",
            ],
            "keywords": [
                "presets",
                "templates",
                "bavaria cs",
                "applied sciences",
                "preconfigured members",
                "regional tech",
            ],
            "prompts": [
                "What benchmark presets are available in GEOlyse?",
                "How do I instantiate a cluster from a preset template?",
            ],
            "short_answer": (
                "Benchmark presets are built-in comparison templates curated for higher-education benchmarking. They include preconfigured "
                "member institutions, targeted faculty URL paths (such as computer science departments), and balanced crawl limits."
            ),
            "steps": [
                "Click Create Benchmark from the Benchmarks screen.",
                "Browse the Preset Templates gallery (e.g., Bavaria Computer Science, Regional Tech, or Applied Sciences HAW/TH).",
                "Inspect the suggested universities, domains, and pre-filtered path prefixes.",
                "Select your preferred preset and designate which member represents your Primary institution.",
                "Click Instantiate Preset to automatically create the cluster and attach member projects.",
            ],
            "what_happens_next": (
                "GEOlyse links existing projects matching the preset domains or creates new project references if needed. "
                "Faculty-level crawl scopes (such as specific departmental prefixes) are applied immediately to ensure fair comparisons."
            ),
            "important_notes": [
                "Popular presets include the Bavaria Computer Science Benchmark (THWS vs TUM vs TH Nürnberg vs HM München).",
                "Presets pre-filter domains to specific faculties so massive central university portals do not skew academic comparisons.",
                "You can customize or adjust any preset member's settings after creation without restrictions.",
            ],
        },
        "de": {
            "title": "Benchmark-Vorlagen verwenden",
            "intents": [
                "Benchmark-Vorlage nutzen",
                "integrierte Benchmark-Templates",
                "Bayern Informatik Vorlage",
                "vorkonfigurierte Hochschulvergleiche",
            ],
            "keywords": [
                "Vorlagen",
                "Templates",
                "Informatik Bayern",
                "Hochschulen für angewandte Wissenschaften",
                "vorkonfigurierte Mitglieder",
                "Regionaler Tech",
            ],
            "prompts": [
                "Welche Benchmark-Vorlagen stehen in GEOlyse zur Verfügung?",
                "Wie erstelle ich einen Cluster aus einem Template?",
            ],
            "short_answer": (
                "Benchmark-Vorlagen sind vorgefertigte Vergleichs-Templates für den Hochschulbereich. Sie enthalten vorkonfigurierte "
                "Mitgliedshochschulen, gezielte Fakultätspfade (z. B. Informatik-Fakultäten) und abgestimmte Crawl-Begrenzungen."
            ),
            "steps": [
                "Klicken Sie auf der Benchmark-Übersichtsseite auf Benchmark erstellen.",
                "Wählen Sie eine der Vorlagen aus (z. B. Bayern Informatik Benchmark, Regionaler Tech-Vergleich oder HAW-Liga).",
                "Prüfen Sie die enthaltenen Hochschulen, Domains und vordefinierten Pfadpräfixe.",
                "Wählen Sie die Vorlage aus und bestimmen Sie, welches Mitglied als Ihre Primäreinrichtung fungieren soll.",
                "Klicken Sie auf Vorlage anwenden, um den Cluster und seine Mitglieder automatisch einzurichten.",
            ],
            "what_happens_next": (
                "GEOlyse verknüpft bestehende Projekte mit übereinstimmenden Domains oder legt diese bei Bedarf an. "
                "Die spezifischen Fakultätspfade werden sofort als Filter hinterlegt, um einen fairen Vergleich sicherzustellen."
            ),
            "important_notes": [
                "Zu den Standard-Vorlagen zählt der Bayern Informatik Benchmark (THWS vs. TUM vs. TH Nürnberg vs. HM München).",
                "Die Vorlagen fokussieren gezielt auf Fachbereiche, damit große zentrale Hochschulportale den Vergleich nicht verzerren.",
                "Nach der Erstellung können alle Pfade und Limits der Vorlage individuell nachjustiert werden.",
            ],
        },
    })

    # 19. custom-benchmark
    articles_data.append({
        "category": "benchmarks",
        "id": "custom-benchmark",
        "actions": ["open_create_benchmark", "open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["create-benchmark-cluster", "benchmark-presets", "add-project-to-benchmark"],
        "en": {
            "title": "Configuring Custom Benchmark Clusters",
            "intents": [
                "create custom benchmark",
                "bespoke benchmark group",
                "custom peer selection",
                "tailored university comparison",
            ],
            "keywords": [
                "custom benchmark",
                "custom cluster",
                "peer group",
                "tailored scope",
                "discipline selection",
                "institutional comparison",
            ],
            "prompts": [
                "How do I build a custom benchmark cluster from scratch?",
                "Can I define custom peer groups for specialized faculties?",
            ],
            "short_answer": (
                "Custom benchmark clusters allow you to create tailored peer groups comparing any combination of universities or faculties. "
                "You define the cluster name, target discipline, members, and custom path scopes to match your strategic positioning goals."
            ),
            "steps": [
                "Navigate to Benchmarks and click Create Benchmark.",
                "Select Custom Benchmark to start with an empty configuration.",
                "Enter a descriptive name (e.g., 'National Business Informatics League') and choose the relevant academic discipline.",
                "Add your primary project and select one or more competitor projects from your catalog.",
                "Configure member crawl scopes and save the cluster.",
            ],
            "what_happens_next": (
                "Your custom cluster is immediately available for comparative analyses. You can run batch audits across members "
                "and compare leaderboards tailored to your institution's specific competitive set."
            ),
            "important_notes": [
                "There is no limit to the number of competitor projects you can include in a custom cluster.",
                "Custom clusters can mix universities of applied sciences, research universities, and specialized technical institutes.",
                "You can re-order members or change the designated primary project at any time in the settings.",
            ],
        },
        "de": {
            "title": "Individuelle Benchmark-Cluster konfigurieren",
            "intents": [
                "individuellen Benchmark anlegen",
                "eigene Benchmark-Gruppe",
                "freie Peer-Auswahl",
                "maßgeschneiderter Hochschulvergleich",
            ],
            "keywords": [
                "individueller Benchmark",
                "eigener Cluster",
                "Peer-Gruppe",
                "angepasster Umfang",
                "Disziplinwahl",
                "Hochschulvergleich",
            ],
            "prompts": [
                "Wie baue ich einen individuellen Benchmark-Cluster von Grund auf auf?",
                "Kann ich eigene Peer-Gruppen für spezialisierte Fakultäten anlegen?",
            ],
            "short_answer": (
                "Individuelle Benchmark-Cluster ermöglichen maßgeschneiderte Vergleichsgruppen aus beliebigen Hochschulen und Fakultäten. "
                "Sie bestimmen Name, Fachdisziplin, Teilnehmer und spezifische Pfade passend zu Ihren strategischen Zielen."
            ),
            "steps": [
                "Gehen Sie zu Benchmarks und klicken Sie auf Benchmark erstellen.",
                "Wählen Sie Individuellen Benchmark anlegen, um ohne Vorlage zu starten.",
                "Geben Sie einen präzisen Namen ein (z. B. 'Bundesweiter Wirtschaftsinformatik-Vergleich') und wählen Sie die Fachdisziplin.",
                "Fügen Sie Ihre Primärhochschule sowie Mitbewerber-Projekte aus Ihrem Projektkatalog hinzu.",
                "Legen Sie die Pfadfilter für jedes Mitglied fest und speichern Sie den Cluster.",
            ],
            "what_happens_next": (
                "Der eigene Cluster steht sofort für vergleichende Analysen bereit. Sie können gemeinsame Audits starten "
                "und Ranglisten speziell für Ihre strategische Peer-Gruppe auswerten."
            ),
            "important_notes": [
                "Die Anzahl der Mitbewerber-Projekte in einem individuellen Cluster ist nicht beschränkt.",
                "Individuelle Cluster können Universitäten, Hochschulen für angewandte Wissenschaften und Fachbereiche flexibel kombinieren.",
                "Die Zuweisung der Primärrolle und die Reihenfolge der Mitglieder können jederzeit angepasst werden.",
            ],
        },
    })

    # 20. add-project-to-benchmark
    articles_data.append({
        "category": "benchmarks",
        "id": "add-project-to-benchmark",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["remove-project-from-benchmark", "benchmark-member-settings", "create-benchmark-cluster"],
        "en": {
            "title": "Adding Projects to a Benchmark Cluster",
            "intents": [
                "add project to benchmark",
                "include competitor in cluster",
                "add member institution",
                "attach university to benchmark",
            ],
            "keywords": [
                "add project",
                "cluster members",
                "competitor institution",
                "primary role",
                "member list",
                "project attachment",
            ],
            "prompts": [
                "How do I add a competitor project to an existing benchmark cluster?",
                "Can one project belong to multiple benchmark clusters?",
            ],
            "short_answer": (
                "You can add any existing project to a benchmark cluster through the cluster's settings page. When adding a project, "
                "you specify its role (Primary or Competitor) and define cluster-specific crawl paths for fair comparison."
            ),
            "steps": [
                "Open the benchmark cluster you want to modify.",
                "Click on the Cluster Settings tab or action icon.",
                "In the Members section, click Add Project Member.",
                "Select an existing project from the dropdown list or register a new university project.",
                "Set the role to Competitor (or Primary if changing your focal institution) and click Save Member.",
            ],
            "what_happens_next": (
                "The project is linked to the cluster as a member. It appears on comparative ranking tables, score comparison charts, "
                "and curriculum matrices during subsequent benchmark evaluations."
            ),
            "important_notes": [
                "Adding a project to a cluster does not alter the project's own global crawler settings or existing audit history.",
                "A project can be a Primary member in one cluster and a Competitor member in another cluster simultaneously.",
                "Ensure that the added project has valid crawl paths relevant to the cluster's academic discipline.",
            ],
        },
        "de": {
            "title": "Projekte zu einem Benchmark-Cluster hinzufügen",
            "intents": [
                "Projekt zu Benchmark hinzufügen",
                "Mitbewerber in Cluster aufnehmen",
                "Mitgliedshochschule hinzufügen",
                "Projekt verknüpfen",
            ],
            "keywords": [
                "Projekt hinzufügen",
                "Cluster-Mitglieder",
                "Mitbewerber-Einrichtung",
                "Primärrolle",
                "Mitgliederliste",
                "Projektverknüpfung",
            ],
            "prompts": [
                "Wie füge ich ein Mitbewerber-Projekt zu einem bestehenden Cluster hinzu?",
                "Kann ein Projekt mehreren Benchmark-Clustern angehören?",
            ],
            "short_answer": (
                "Sie können jedes bestehende Projekt über die Cluster-Einstellungen zu einem Benchmark-Cluster hinzufügen. "
                "Beim Hinzufügen legen Sie die Rolle (Primär oder Mitbewerber) und die spezifischen Pfade für den Vergleich fest."
            ),
            "steps": [
                "Öffnen Sie den gewünschten Benchmark-Cluster.",
                "Wechseln Sie in die Cluster-Einstellungen.",
                "Klicken Sie im Bereich Mitglieder auf Projekt-Mitglied hinzufügen.",
                "Wählen Sie ein bestehendes Projekt aus der Liste oder erfassen Sie eine neue Einrichtung.",
                "Legen Sie die Rolle als 'Mitbewerber' (oder 'Primär') fest und speichern Sie das Mitglied.",
            ],
            "what_happens_next": (
                "Das Projekt wird mit dem Cluster verknüpft und erscheint ab sofort in allen vergleichenden Ranglisten, "
                "Kriterien-Diagrammen und der Curriculum-Matrix des Clusters."
            ),
            "important_notes": [
                "Das Hinzufügen zu einem Cluster verändert weder die globalen Einstellungen noch die Historie des Projekts.",
                "Dasselbe Projekt kann in einem Cluster als Primäreinrichtung und in einem anderen als Mitbewerber geführt werden.",
                "Achten Sie darauf, dass die Pfade des hinzugefügten Projekts zur gewählten Fachdisziplin des Clusters passen.",
            ],
        },
    })

    # 21. remove-project-from-benchmark
    articles_data.append({
        "category": "benchmarks",
        "id": "remove-project-from-benchmark",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["add-project-to-benchmark", "benchmark-settings", "delete-benchmark-cluster"],
        "en": {
            "title": "Removing Projects from a Benchmark Cluster",
            "intents": [
                "remove project from benchmark",
                "detach member from cluster",
                "delete project from benchmark",
                "unassign competitor",
            ],
            "keywords": [
                "remove project",
                "detach member",
                "membership deletion",
                "data preservation",
                "cluster settings",
                "unassign",
            ],
            "prompts": [
                "Does removing a project from a benchmark cluster delete the project?",
                "How do I remove a member project from a cluster?",
            ],
            "short_answer": (
                "Removing a project from a benchmark cluster detaches its membership from that comparison group. It strictly removes "
                "the association record; the underlying project, its crawl data, and all historical audit runs remain 100% intact."
            ),
            "steps": [
                "Open the benchmark cluster and navigate to Cluster Settings.",
                "Scroll down to the Members list.",
                "Find the project you wish to remove and click the Remove Member (trash or unlink) icon.",
                "Confirm the detachment in the confirmation dialog.",
            ],
            "what_happens_next": (
                "The project is unlinked from the cluster and no longer appears in this cluster's rankings or comparative charts. "
                "The project itself remains completely operational and accessible from the main Projects screen."
            ),
            "important_notes": [
                "Detaching a member project never deletes the project record, URLs, snapshots, or score history.",
                "If you remove the Primary institution, designate a new Primary member so gap analyses calculate correctly.",
                "You can re-add the removed project to the cluster at any time without data loss.",
            ],
        },
        "de": {
            "title": "Projekte aus einem Benchmark-Cluster entfernen",
            "intents": [
                "Projekt aus Benchmark entfernen",
                "Mitglied aus Cluster lösen",
                "Projekt im Benchmark löschen",
                "Mitbewerber abkoppeln",
            ],
            "keywords": [
                "Projekt entfernen",
                "Mitglied lösen",
                "Mitgliedschaft löschen",
                "Datenerhalt",
                "Cluster-Einstellungen",
                "abkoppeln",
            ],
            "prompts": [
                "Löscht das Entfernen eines Projekts aus einem Cluster das eigentliche Projekt?",
                "Wie entferne ich ein Mitgliedsprojekt aus einem Cluster?",
            ],
            "short_answer": (
                "Das Entfernen eines Projekts aus einem Benchmark-Cluster löst lediglich die Mitgliedschaft in dieser Vergleichsgruppe. "
                "Das zugrundeliegende Projekt, alle gecrawlten Seiten und die gesamte Analyse-Historie bleiben zu 100 % erhalten."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster und wechseln Sie in die Cluster-Einstellungen.",
                "Scrollen Sie zur Mitgliederliste.",
                "Klicken Sie beim gewünschten Projekt auf das Symbol Mitglied entfernen (Mülleimer oder Entkoppeln).",
                "Bestätigen Sie das Lösen der Verknüpfung im Dialogfenster.",
            ],
            "what_happens_next": (
                "Die Verknüpfung wird aufgehoben und das Projekt erscheint nicht mehr in den Ranglisten dieses Clusters. "
                "Das Projekt selbst bleibt in der Hauptansicht unter Projekte uneingeschränkt verfügbar."
            ),
            "important_notes": [
                "Das Entfernen löscht niemals das eigentliche Projekt, dessen Webseiten, Snapshots oder Prüfberichte.",
                "Wird die Primäreinrichtung entfernt, bestimmen Sie ein anderes Mitglied als Primärprojekt für korrekte Vergleiche.",
                "Das Projekt kann dem Cluster jederzeit ohne Datenverlust wieder hinzugefügt werden.",
            ],
        },
    })

    # 22. benchmark-member-settings
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-member-settings",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-member-crawl-scope", "benchmark-member-limits", "add-project-to-benchmark"],
        "en": {
            "title": "Benchmark Member Settings and Overrides",
            "intents": [
                "configure benchmark member settings",
                "cluster member overrides",
                "adjust member crawl parameters",
                "customize member scope",
            ],
            "keywords": [
                "member settings",
                "cluster overrides",
                "crawl scope",
                "url limits",
                "isolated configuration",
                "membership",
            ],
            "prompts": [
                "Do member settings in a benchmark change the main project settings?",
                "What parameters can be overridden for a benchmark member?",
            ],
            "short_answer": (
                "Benchmark Member Settings allow you to define cluster-specific crawl scopes, path prefixes, and limits for each "
                "member university. These overrides apply strictly during benchmark runs and never modify the parent project's global settings."
            ),
            "steps": [
                "Open the benchmark cluster and enter Cluster Settings.",
                "Locate the member institution you want to configure and click Edit Member Config.",
                "Adjust member-specific fields: Website URL, Allowed Hosts, Include Path Prefixes, Exclude Path Prefixes, and URL limits.",
                "Click Save Configuration to apply the cluster overrides.",
            ],
            "what_happens_next": (
                "When benchmark analyses are triggered, the crawler evaluates the institution strictly against these custom path "
                "and URL constraints, ensuring a scoped, apples-to-apples comparison across all member universities."
            ),
            "important_notes": [
                "Member overrides reside in the cluster membership entity, keeping the shared project record pristine.",
                "A university can be scoped to its Computer Science faculty in one cluster and to its Engineering faculty in another.",
                "Available overrides include website URL, allowed hosts, include/exclude path prefixes, max URLs, max depth, and max PDFs.",
            ],
        },
        "de": {
            "title": "Mitgliedereinstellungen und Overrides im Benchmark",
            "intents": [
                "Benchmark-Mitgliedereinstellungen konfigurieren",
                "Cluster-Mitglieder Overrides",
                "Crawl-Parameter für Mitglied anpassen",
                "Mitgliederumfang einstellen",
            ],
            "keywords": [
                "Mitgliedereinstellungen",
                "Cluster-Overrides",
                "Crawl-Umfang",
                "URL-Limits",
                "isolierte Konfiguration",
                "Mitgliedschaft",
            ],
            "prompts": [
                "Verändern Mitgliedereinstellungen im Benchmark die Haupteinstellungen des Projekts?",
                "Welche Parameter können für ein Mitglied überschrieben werden?",
            ],
            "short_answer": (
                "Mitgliedereinstellungen im Benchmark ermöglichen clusterspezifische Crawl-Pfade, Filter und Grenzwerte für jede "
                "Mitgliedshochschule. Diese Overrides gelten ausschließlich bei Benchmark-Analysen und verändern das Hauptprojekt nicht."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster und wechseln Sie in die Cluster-Einstellungen.",
                "Suchen Sie die gewünschte Hochschule und klicken Sie auf Mitgliedskonfiguration bearbeiten.",
                "Passen Sie Pfade und Limits an: Website-URL, erlaubte Hosts, Pfadpräfixe sowie maximale URL- und PDF-Zahlen.",
                "Klicken Sie auf Konfiguration speichern, um die clusterspezifischen Overrides zu sichern.",
            ],
            "what_happens_next": (
                "Bei Ausführung einer Benchmark-Analyse beachtet der Crawler exakt diese Grenzwerte, wodurch ein präziser und "
                "fairer Vergleich zwischen den Fachbereichen der teilnehmenden Hochschulen gewährleistet wird."
            ),
            "important_notes": [
                "Overrides werden in der Mitgliedschaftsrelation gespeichert und berühren die globalen Projektdaten nicht.",
                "Eine Universität kann in einem Cluster auf Informatik und in einem anderen auf Maschinenbau eingegrenzt werden.",
                "Zu den einstellbaren Overrides gehören Start-URL, erlaubte Hosts, Pfadfilter, maximale URL-Anzahl, Tiefe und PDF-Limits.",
            ],
        },
    })

    # 23. benchmark-member-crawl-scope
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-member-crawl-scope",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-member-settings", "benchmark-member-limits", "trigger-benchmark-analysis"],
        "en": {
            "title": "Configuring Member Crawl Scopes",
            "intents": [
                "set member crawl scope",
                "path prefix override for benchmark",
                "scope university faculty crawl",
                "benchmark path filters",
            ],
            "keywords": [
                "crawl scope",
                "path prefixes",
                "faculty subpath",
                "allowed hosts",
                "comparative baseline",
                "member isolation",
            ],
            "prompts": [
                "Why should I limit a benchmark member's crawl scope to a faculty path?",
                "How do I set include path prefixes for a benchmark member?",
            ],
            "short_answer": (
                "Configuring member crawl scopes restricts the crawler to specific faculty or department directories (e.g., `/fakultaeten/in/`). "
                "This ensures balanced, faculty-level comparisons without crawling unrelated university portals, cafeterias, or administration."
            ),
            "steps": [
                "Navigate to Cluster Settings for your benchmark.",
                "Click Edit Member Config for the target university.",
                "Under Include Path Prefixes, enter specific department subpaths (e.g., `/informatik/`, `/cit/studium/`).",
                "Under Exclude Path Prefixes, add paths to skip, such as news archives, events, or intranet directories.",
                "Save the configuration to apply the scope.",
            ],
            "what_happens_next": (
                "During benchmark crawls, the crawler only discovers and evaluates URLs matching the configured path prefixes. "
                "Scores reflect true faculty and study program capabilities rather than general institutional web volume."
            ),
            "important_notes": [
                "Large universities often host multiple faculties on one domain; path prefixing isolates the exact subject of study.",
                "Include prefixes accept leading slashes, such as `/studiengaenge/` or `/fakultaet-07/`.",
                "Path scopes configured inside a benchmark never alter the project's default root crawl configuration.",
            ],
        },
        "de": {
            "title": "Crawl-Umfang für Benchmark-Mitglieder konfigurieren",
            "intents": [
                "Crawl-Umfang für Mitglied festlegen",
                "Pfadpräfix-Override für Benchmark",
                "Fakultäts-Crawl eingrenzen",
                "Benchmark-Pfadfilter",
            ],
            "keywords": [
                "Crawl-Umfang",
                "Pfadpräfixe",
                "Fakultätspfad",
                "erlaubte Hosts",
                "Vergleichsbasis",
                "Mitgliederisolierung",
            ],
            "prompts": [
                "Warum sollte ich den Crawl-Umfang eines Mitglieds auf einen Fakultätspfad beschränken?",
                "Wie lege ich Pfadpräfixe für ein Benchmark-Mitglied fest?",
            ],
            "short_answer": (
                "Die Konfiguration des Crawl-Umfangs beschränkt die Analyse auf spezifische Fakultätsverzeichnisse (z. B. `/fakultaeten/in/`). "
                "Dies gewährleistet faire Fachbereichsvergleiche, ohne fachfremde Hochschulseiten, Mensapläne oder Verwaltung zu erfassen."
            ),
            "steps": [
                "Öffnen Sie die Cluster-Einstellungen Ihres Benchmarks.",
                "Klicken Sie bei der gewünschten Hochschule auf Mitgliedskonfiguration bearbeiten.",
                "Tragen Sie unter Einzuschließende Pfadpräfixe spezifische Teilpfade ein (z. B. `/informatik/`, `/cit/studium/`).",
                "Definieren Sie unter Auszuschließende Pfadpräfixe Verzeichnisse wie News-Archive, Terminkalender oder Intranet.",
                "Speichern Sie die Konfiguration.",
            ],
            "what_happens_next": (
                "Bei der Benchmark-Analyse erfasst der Crawler ausschließlich Seiten, die mit den definierten Pfadpräfixen beginnen. "
                "Die berechneten Scores spiegeln exakt die Qualität des Fachbereichs und der Studiengänge wider."
            ),
            "important_notes": [
                "Große Hochschulen vereinen viele Fachbereiche unter einer Domain; Pfadfilter isolieren das gewünschte Studienfeld.",
                "Pfadpräfixe werden mit führendem Schrägstrich angegeben, beispielsweise `/studiengang/` oder `/fakultaet-07/`.",
                "Im Benchmark eingestellte Pfadfilter überschreiben nicht die standardmäßige Hauptkonfiguration des Projekts.",
            ],
        },
    })

    # 24. benchmark-member-limits
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-member-limits",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-member-settings", "benchmark-member-crawl-scope", "trigger-benchmark-analysis"],
        "en": {
            "title": "Member URL and Depth Limits in Benchmarks",
            "intents": [
                "set member crawl limits",
                "configure max urls in benchmark",
                "benchmark member depth limit",
                "adjust pdf limits per member",
            ],
            "keywords": [
                "member limits",
                "max urls",
                "max depth",
                "max pdfs",
                "crawl constraints",
                "balanced audit",
            ],
            "prompts": [
                "How do member URL limits ensure fair benchmark comparisons?",
                "Where do I configure max depth and max URLs for a benchmark member?",
            ],
            "short_answer": (
                "Member limits establish maximum thresholds for URLs, crawl depth, and linked PDFs for each institution in a benchmark. "
                "Setting uniform limits ensures balanced sample sizes and prevents one massive website from dominating comparative metrics."
            ),
            "steps": [
                "Open Cluster Settings within your benchmark cluster.",
                "Click Edit Member Config next to the institution you want to configure.",
                "Set Max URLs (e.g., 25 or 50 pages) to cap the number of audited pages.",
                "Set Max Depth (e.g., 3 levels) to constrain crawler traversal distance from the starting URL.",
                "Set Max PDFs (e.g., 5 documents) to control module handbook and curriculum PDF evaluations.",
                "Click Save Configuration.",
            ],
            "what_happens_next": (
                "During cluster audits, the crawler halts once the member's configured ceiling is reached, producing comparable, "
                "statistically balanced samples across all competing institutions."
            ),
            "important_notes": [
                "Preset templates default to 25 URLs, depth 3, and 5 PDFs per member for fast, reliable comparisons.",
                "Balanced limits prevent larger university domains with thousands of sub-pages from distorting overall score averages.",
                "Member limits apply only to runs triggered from this benchmark cluster.",
            ],
        },
        "de": {
            "title": "URL- und Tiefenbegrenzungen für Benchmark-Mitglieder",
            "intents": [
                "Crawl-Limits für Mitglied festlegen",
                "maximale URLs im Benchmark konfigurieren",
                "Tiefenlimit für Mitglied",
                "PDF-Limits pro Mitglied anpassen",
            ],
            "keywords": [
                "Mitgliederlimits",
                "maximale URLs",
                "maximale Tiefe",
                "maximale PDFs",
                "Crawl-Einschränkungen",
                "ausgewogenes Audit",
            ],
            "prompts": [
                "Wie sorgen URL-Limits für faire Benchmark-Vergleiche?",
                "Wo konfiguriere ich maximale Tiefe und URLs für ein Mitglied?",
            ],
            "short_answer": (
                "Mitgliederlimits definieren Obergrenzen für Seitenzahlen, Crawl-Tiefe und verlinkte PDFs pro Hochschule im Benchmark. "
                "Einheitliche Limits stellen sicher, dass alle Hochschulen mit vergleichbarer Stichprobengröße neutral auditiert werden."
            ),
            "steps": [
                "Öffnen Sie die Cluster-Einstellungen im gewünschten Benchmark.",
                "Wählen Sie bei der entsprechenden Hochschule Mitgliedskonfiguration bearbeiten.",
                "Tragen Sie die Maximale URL-Anzahl ein (z. B. 25 oder 50 Seiten).",
                "Legen Sie die Maximale Crawl-Tiefe fest (z. B. 3 Klickeckebenen ab Startseite).",
                "Begrenzen Sie die Maximale PDF-Anzahl (z. B. 5 Dokumente für Modulhandbücher und Studienpläne).",
                "Klicken Sie auf Konfiguration speichern.",
            ],
            "what_happens_next": (
                "Der Crawler stoppt die Erfassung, sobald das eingestellte Limit erreicht ist. Dadurch entstehen gleichwertige, "
                "statistisch ausgewogene Datensätze für alle beteiligten Mitbewerber."
            ),
            "important_notes": [
                "Standard-Vorlagen nutzen typischerweise 25 URLs, Tiefe 3 und 5 PDFs für schnelle und aussagekräftige Benchmarks.",
                "Einheitliche Limits verhindern, dass extrem umfangreiche Hochschulportale kleinere Fachbereichsseiten verzerren.",
                "Die Limits gelten ausschließlich für Analysen, die aus diesem Benchmark-Cluster angestoßen werden.",
            ],
        },
    })

    # 25. trigger-benchmark-analysis
    articles_data.append({
        "category": "benchmarks",
        "id": "trigger-benchmark-analysis",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-analytics", "benchmark-member-settings", "benchmark-rankings"],
        "en": {
            "title": "Triggering Benchmark Analysis",
            "intents": [
                "run benchmark analysis",
                "start cluster audit",
                "trigger comparative run",
                "execute benchmark pipeline",
            ],
            "keywords": [
                "trigger analysis",
                "batch audit",
                "cluster pipeline",
                "comparative run",
                "queued runs",
                "benchmarking",
            ],
            "prompts": [
                "How do I run an analysis across all projects in a benchmark cluster?",
                "What happens when a benchmark analysis is triggered?",
            ],
            "short_answer": (
                "Triggering a benchmark analysis initiates automated comparative pipeline runs across all member institutions in the cluster. "
                "The pipeline crawlers, extractors, and LLM evaluators run in sequence or parallel according to your global limit settings."
            ),
            "steps": [
                "Navigate to your benchmark cluster from the Benchmarks screen.",
                "Inspect the member list to confirm that crawl scopes and paths are properly configured.",
                "Click the Trigger Cluster Analysis button in the header toolbar.",
                "Confirm execution in the modal dialog to dispatch the pipeline runs.",
            ],
            "what_happens_next": (
                "A pipeline run is queued for each member project using its cluster-specific crawl overrides. Progress bars show "
                "crawl, PDF parsing, and score synthesis. Once complete, ranking leaderboards and criteria comparisons update automatically."
            ),
            "important_notes": [
                "Triggering a cluster audit respects global worker concurrency limits to prevent overwhelming server resources.",
                "If a member project already has an active run in progress, the cluster triggers runs for remaining members.",
                "Completed runs update both the individual project's score history and the aggregate cluster benchmark metrics.",
            ],
        },
        "de": {
            "title": "Benchmark-Analyse ausführen",
            "intents": [
                "Benchmark-Analyse starten",
                "Cluster-Audit anstoßen",
                "vergleichenden Lauf starten",
                "Benchmark-Pipeline ausführen",
            ],
            "keywords": [
                "Analyse ausführen",
                "Sammelaudit",
                "Cluster-Pipeline",
                "Vergleichslauf",
                "Pipeline-Starts",
                "Benchmarking",
            ],
            "prompts": [
                "Wie starte ich eine Analyse für alle Projekte eines Benchmark-Clusters?",
                "Was geschieht, wenn eine Benchmark-Analyse gestartet wird?",
            ],
            "short_answer": (
                "Das Starten einer Benchmark-Analyse stößt automatisierte Pipeline-Läufe für alle Mitgliedshochschulen des Clusters an. "
                "Crawling, Dokumentenextraktion und KI-Evaluierung laufen unter Berücksichtigung der globalen Limits ab."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster in der Benchmark-Übersicht.",
                "Überprüfen Sie kurz die Mitgliederliste und die hinterlegten Pfade.",
                "Klicken Sie oben auf die Schaltfläche Cluster-Analyse starten.",
                "Bestätigen Sie die Ausführung im Dialogfenster, um die Pipeline-Läufe einzureihen.",
            ],
            "what_happens_next": (
                "Für jedes Mitglied wird ein eigener Analyselauf mit den spezifischen Cluster-Pfadeinstellungen gestartet. "
                "Fortschrittsanzeigen visualisieren Crawling, PDF-Auswertung und Synthese. Nach Abschluss aktualisieren sich alle Ranglisten."
            ),
            "important_notes": [
                "Die Ausführung beachtet globale Worker-Limits, um eine Überlastung der Systemressourcen zu verhindern.",
                "Läuft für ein Mitglied bereits eine Analyse, werden die Läufe für die übrigen Mitglieder gestartet.",
                "Abgeschlossene Läufe aktualisieren sowohl die Historie des Einzelprojekts als auch die Benchmark-Gesamtübersicht.",
            ],
        },
    })

    # 26. benchmark-analytics
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-analytics",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-rankings", "benchmark-score-comparison", "dashboard-analytics"],
        "en": {
            "title": "Benchmark Comparative Analytics",
            "intents": [
                "view benchmark analytics",
                "comparative cluster dashboard",
                "benchmark radar chart",
                "analyze peer metrics",
            ],
            "keywords": [
                "benchmark analytics",
                "comparative dashboard",
                "customizable widgets",
                "spider chart",
                "score distribution",
                "localStorage",
            ],
            "prompts": [
                "How do I read comparative analytics in a benchmark cluster?",
                "Can I customize the benchmark analytics dashboard?",
            ],
            "short_answer": (
                "Benchmark Comparative Analytics provides side-by-side metric visualizations contrasting member institutions across "
                "all six canonical criteria. Built on the CustomizableDashboard engine, you can edit layouts and persist widget cards locally."
            ),
            "steps": [
                "Open your benchmark cluster from the Benchmarks screen.",
                "Navigate to the Comparative Analytics tab.",
                "Examine comparative charts such as the Multi-Institution Spider Radar and Criteria Boxplots.",
                "Click Edit Layout to add, remove, or rearrange benchmark analytics cards.",
                "Click Save Layout to persist your preferred dashboard configuration in browser localStorage.",
            ],
            "what_happens_next": (
                "You instantly spot institutional strengths and weaknesses relative to peer competitors. For example, your faculty "
                "might excel in Evidence and Authority while lagging behind competitors in Citation or Coverage."
            ),
            "important_notes": [
                "Comparative analytics cards reflect the most recent completed run for each cluster member.",
                "Customized widget arrangements are saved per cluster scope in browser localStorage.",
                "Standard widgets include Peer Score Radar, Criteria Delta Leaderboard, and Crawl Summary Statistics.",
            ],
        },
        "de": {
            "title": "Vergleichende Benchmark-Analysen",
            "intents": [
                "Benchmark-Analysen ansehen",
                "vergleichendes Cluster-Dashboard",
                "Benchmark-Netzdiagramm",
                "Peer-Metriken analysieren",
            ],
            "keywords": [
                "Benchmark-Analysen",
                "Vergleichs-Dashboard",
                "anpassbare Widgets",
                "Netzdiagramm",
                "Score-Verteilung",
                "lokale Speicherung",
            ],
            "prompts": [
                "Wie lese ich die vergleichenden Analysen im Benchmark-Cluster?",
                "Kann ich das Benchmark-Analyse-Dashboard anpassen?",
            ],
            "short_answer": (
                "Vergleichende Benchmark-Analysen visualisieren die Performance aller Mitgliedshochschulen anhand der sechs kanonischen "
                "Kriterien im direkten Gegenüber. Auf Basis von CustomizableDashboard können Sie Karten anordnen und Layouts lokal speichern."
            ),
            "steps": [
                "Wählen Sie Ihren Benchmark-Cluster in der Übersicht aus.",
                "Wechseln Sie zum Reiter Vergleichende Analysen.",
                "Prüfen Sie Diagramme wie das Multi-Hochschul-Netzdiagramm oder Kriterien-Vergleiche.",
                "Klicken Sie auf Layout bearbeiten, um Analysekarten hinzuzufügen, zu verschieben oder in der Größe anzupassen.",
                "Klicken Sie auf Layout speichern, um die Ansicht im localStorage Ihres Browsers zu sichern.",
            ],
            "what_happens_next": (
                "Sie erkennen sofort strategische Stärken und Optimierungspotenziale im Vergleich zum Wettbewerb. So sehen Sie etwa, "
                "ob Ihre Fakultät bei Evidence führt, aber bei Citation oder Coverage Rückstände aufweist."
            ),
            "important_notes": [
                "Die Diagramme basieren auf dem jeweils jüngsten abgeschlossenen Analyselauf der einzelnen Mitglieder.",
                "Individuelle Dashboard-Anordnungen werden clusterspezifisch im Browserspeicher (localStorage) gesichert.",
                "Zu den Kernwidgets gehören Peer-Radar, Delta-Bestenlisten und aggregierte Crawl-Übersichten.",
            ],
        },
    })

    # 27. benchmark-rankings
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-rankings",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-analytics", "benchmark-score-comparison", "curriculum-matrix"],
        "en": {
            "title": "Benchmark Peer Rankings",
            "intents": [
                "view benchmark rankings",
                "competitive university leaderboard",
                "compare overall geo ranking",
                "peer institution standings",
            ],
            "keywords": [
                "rankings",
                "leaderboard",
                "peer standings",
                "overall score",
                "competitive positioning",
                "benchmark order",
            ],
            "prompts": [
                "How are institutions ranked within a benchmark cluster?",
                "Can rankings be filtered by individual criteria?",
            ],
            "short_answer": (
                "Benchmark Peer Rankings display a competitive leaderboard ordering member universities by their overall GEO score. "
                "You can inspect rank positions, view delta score differences from the leader, and sort by specific evaluation criteria."
            ),
            "steps": [
                "Open your benchmark cluster and locate the Peer Rankings table.",
                "Review the rank column, institution name, domain, overall GEO score, and primary/competitor status.",
                "Click on table column headers (e.g., Coverage, Evidence, Authority) to re-sort the leaderboard by individual criteria.",
                "Identify which competitor holds the leading score and examine the score gap separating your primary institution.",
            ],
            "what_happens_next": (
                "Sorting reveals specialized peer leaders. A competitor might rank highest overall while your primary institution "
                "leads in Evidence citations or PDF curriculum documentation."
            ),
            "important_notes": [
                "Rankings calculate automatically from the latest synthesized score for each member project.",
                "The primary institution is highlighted with a distinctive badge for rapid visual orientation.",
                "Equal scores share rank numbers, and delta indicators display the distance to the cluster champion.",
            ],
        },
        "de": {
            "title": "Benchmark-Ranglisten und Peer-Ranking",
            "intents": [
                "Benchmark-Rangliste ansehen",
                "Hochschul-Bestenliste",
                "Gesamt-GEO-Ranking vergleichen",
                "Peer-Positionierung",
            ],
            "keywords": [
                "Ranglisten",
                "Leaderboard",
                "Peer-Stand",
                "Gesamt-Score",
                "Wettbewerbspositionierung",
                "Benchmark-Reihenfolge",
            ],
            "prompts": [
                "Wie werden die Hochschulen im Benchmark-Cluster gerankt?",
                "Können Ranglisten nach einzelnen Kriterien gefiltert werden?",
            ],
            "short_answer": (
                "Die Benchmark-Rangliste bietet eine Bestenliste aller Mitgliedshochschulen, sortiert nach ihrem Gesamt-GEO-Score. "
                "Sie zeigt Platzierungen, Differenzen zum Spitzenreiter und erlaubt das Sortieren nach einzelnen Kriterien."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster und scrollen Sie zur Tabelle der Peer-Rangliste.",
                "Überprüfen Sie Platzierung, Hochschulname, Domain, Gesamt-Score und Kennzeichnung als Primäreinrichtung.",
                "Klicken Sie auf Spaltenüberschriften wie Coverage, Evidence oder Authority, um die Rangliste nach Teilwerten zu sortieren.",
                "Analysieren Sie den Abstand (Delta) Ihrer Primäreinrichtung zum jeweils Erstplatzierten.",
            ],
            "what_happens_next": (
                "Das Sortieren macht fachliche Spitzenpositionen sichtbar. Eine Hochschule kann im Gesamtrang führen, während "
                "Ihre eigene Fakultät bei Belegen oder Modulhandbuch-Verlinkungen die Spitzenposition einnimmt."
            ),
            "important_notes": [
                "Die Platzierungen berechnen sich stets aus den aktuellsten Synthese-Scores der jeweiligen Mitgliedsprojekte.",
                "Die Primäreinrichtung wird farblich hervorgehoben, um die eigene Position sofort erkennbar zu machen.",
                "Punktgleiche Hochschulen teilen sich denselben Rangplatz; Delta-Werte zeigen den genauen Punkteabstand.",
            ],
        },
    })

    # 28. benchmark-score-comparison
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-score-comparison",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-rankings", "benchmark-analytics", "benchmark-page-matches"],
        "en": {
            "title": "Criteria-by-Criteria Score Comparison",
            "intents": [
                "compare criteria scores",
                "six canonical criteria comparison",
                "benchmark score breakdown",
                "peer criteria evaluation",
            ],
            "keywords": [
                "score comparison",
                "six canonical criteria",
                "coverage",
                "evidence",
                "coherence",
                "clarity",
                "authority",
                "citation",
            ],
            "prompts": [
                "How do I compare our university against competitors across all 6 criteria?",
                "Where are criteria score gaps identified in benchmarks?",
            ],
            "short_answer": (
                "The Criteria-by-Criteria Score Comparison deconstructs overall performance into the six canonical criteria: "
                "Coverage, Evidence, Coherence, Clarity, Authority, and Citation. It isolates exact areas where your institution leads or trails peers."
            ),
            "steps": [
                "Navigate to the Score Comparison section of your benchmark cluster.",
                "Inspect the criteria comparison grid displaying each member's score for all six criteria on a 0-100 scale.",
                "Compare your primary institution's score against the cluster median and peer leaders.",
                "Review the automated Gap Analysis column identifying high-priority areas for content improvement.",
            ],
            "what_happens_next": (
                "You can pinpoint specific structural deficiencies. For example, a low Citation score indicates that generative engines "
                "struggle to verify official accreditation or degree program URLs, even if content Coverage is high."
            ),
            "important_notes": [
                "Evaluations strictly reflect the six canonical criteria defined in GEOlyse methodology.",
                "Scores are grounded in factual crawl extracts and academic PDF documentation, not synthetic estimates.",
                "Color-coded delta indicators highlight where your institution outperforms or lags behind competitor averages.",
            ],
        },
        "de": {
            "title": "Kriterienbasierter Score-Vergleich",
            "intents": [
                "Kriterien-Scores vergleichen",
                "Vergleich der sechs kanonischen Kriterien",
                "Score-Aufschlüsselung im Benchmark",
                "Peer-Kriterien-Evaluierung",
            ],
            "keywords": [
                "Score-Vergleich",
                "sechs kanonische Kriterien",
                "Coverage",
                "Evidence",
                "Coherence",
                "Clarity",
                "Authority",
                "Citation",
            ],
            "prompts": [
                "Wie vergleiche ich unsere Hochschule anhand der 6 Kriterien mit Mitbewerbern?",
                "Wo werden Kriterienlücken im Benchmark sichtbar?",
            ],
            "short_answer": (
                "Der kriterienbasierte Score-Vergleich schlüsselt die Gesamtbewertung in die sechs kanonischen Kriterien auf: "
                "Coverage, Evidence, Coherence, Clarity, Authority und Citation. Er zeigt präzise, wo Ihre Einrichtung führt oder Nachholbedarf hat."
            ),
            "steps": [
                "Öffnen Sie den Bereich Score-Vergleich innerhalb Ihres Benchmark-Clusters.",
                "Prüfen Sie die Vergleichstabelle, die alle sechs Kriterien auf einer Skala von 0 bis 100 Punkten gegenüberstellt.",
                "Vergleichen Sie die Punktwerte Ihrer Primärhochschule mit dem Cluster-Mittelwert und den Spitzenreitern.",
                "Analysieren Sie die Lückenanalyse (Gap Analysis) zur Identifikation vorrangiger Optimierungsbereiche.",
            ],
            "what_happens_next": (
                "Sie erkennen spezifische strukturelle Ursachen. Ein niedriger Citation-Wert signalisiert beispielsweise, dass KI-Suchmaschinen "
                "Akkreditierungsnachweise oder Primärquellen schwer zuordnen können, obwohl die thematische Coverage gut ist."
            ),
            "important_notes": [
                "Alle Auswertungen beruhen einheitlich auf den sechs kanonischen Kriterien der GEOlyse-Methodik.",
                "Scores basieren auf realen Textextrakten und analysierten PDF-Studienplänen, nicht auf hypothetischen Schätzungen.",
                "Farbige Abweichungsbalken visualisieren sofort, bei welchen Kriterien Sie den Wettbewerb anführen oder zurückliegen.",
            ],
        },
    })

    # 29. benchmark-page-matches
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-page-matches",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["curriculum-matrix", "benchmark-score-comparison", "benchmark-analytics"],
        "en": {
            "title": "Benchmark Page Matches",
            "intents": [
                "page matches in benchmark",
                "pair degree program pages",
                "compare competitor landing pages",
                "benchmark page pairings",
            ],
            "keywords": [
                "page matches",
                "degree pages",
                "page pairing",
                "micro comparison",
                "study program pages",
                "content type",
            ],
            "prompts": [
                "What is a benchmark page match in GEOlyse?",
                "How do I pair our computer science page with a competitor's page?",
            ],
            "short_answer": (
                "Benchmark Page Matches establish direct pairings between specific degree program pages (e.g., your B.Sc. Computer Science "
                "page versus a competitor's equivalent page). This enables micro-level comparative evaluations of program content and evidence."
            ),
            "steps": [
                "Navigate to the Page Matches tab in your benchmark cluster.",
                "Review existing automated matches formed by matching academic content types.",
                "To add a match, click Pair Pages and select a page from your Primary project.",
                "Select the equivalent competitor page from another cluster member and save the pair.",
            ],
            "what_happens_next": (
                "GEOlyse contrasts the paired pages side-by-side, analyzing how clearly admission requirements, semester schedules, "
                "and career prospects are presented and extracted by AI engines on each respective page."
            ),
            "important_notes": [
                "Page matches power the granular data displayed in the Higher Education Curriculum Matrix.",
                "Automated matching pairs pages sharing identical content types (e.g., Degree Program Landing Pages).",
                "Manual page match pairings can be edited, annotated, or deleted without affecting the crawled pages.",
            ],
        },
        "de": {
            "title": "Benchmark-Seitenabgleiche",
            "intents": [
                "Seitenabgleiche im Benchmark",
                "Studiengangsseiten paaren",
                "Mitbewerber-Landingpages vergleichen",
                "Seitenverknüpfung im Benchmark",
            ],
            "keywords": [
                "Seitenabgleiche",
                "Studiengangsseiten",
                "Seitenpaarung",
                "Detailvergleich",
                "Studienangebote",
                "Inhaltstyp",
            ],
            "prompts": [
                "Was ist ein Seitenabgleich im GEOlyse-Benchmark?",
                "Wie verknüpfe ich unsere Informatik-Webseite mit der eines Mitbewerbers?",
            ],
            "short_answer": (
                "Benchmark-Seitenabgleiche verknüpfen konkrete Studiengangsseiten direkt miteinander (z. B. Ihre B.Sc. Informatik-Landingpage "
                "mit dem Angebot einer Mitbewerber-Hochschule). Dies ermöglicht detaillierte Inhalts- und Evidenzvergleiche auf Seitenebene."
            ),
            "steps": [
                "Öffnen Sie den Reiter Seitenabgleiche in Ihrem Benchmark-Cluster.",
                "Prüfen Sie automatische Treffer, die anhand gleicher Inhaltstypen erkannt wurden.",
                "Klicken Sie auf Seiten paaren, um einen manuellen Abgleich hinzuzufügen, und wählen Sie eine eigene Studiengangsseite.",
                "Wählen Sie die korrespondierende Zielseite der Mitbewerber-Hochschule aus und speichern Sie die Verknüpfung.",
            ],
            "what_happens_next": (
                "GEOlyse stellt beide Webseiten gegenüber und analysiert, wie präzise Zulassungsvoraussetzungen, Semesterzeiten "
                "und Berufsfelder von generativen KI-Modellen auf den jeweiligen Seiten erfasst werden."
            ),
            "important_notes": [
                "Seitenabgleiche bilden das inhaltliche Fundament der Hochschul-Curriculum-Matrix.",
                "Die automatische Erkennung verknüpft Webseiten mit übereinstimmendem Inhaltstyp (z. B. Studiengangs-Landingpage).",
                "Manuelle Paarungen können jederzeit mit Notizen versehen, angepasst oder gelöscht werden.",
            ],
        },
    })

    # 30. curriculum-matrix
    articles_data.append({
        "category": "benchmarks",
        "id": "curriculum-matrix",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-page-matches", "benchmark-rankings", "benchmark-analytics"],
        "en": {
            "title": "Higher Education Curriculum Matrix",
            "intents": [
                "view curriculum matrix",
                "compare study programs in benchmark",
                "analyze degree signals for ai engines",
                "curriculum comparison table",
            ],
            "keywords": [
                "curriculum matrix",
                "degree comparison",
                "ects",
                "standard semesters",
                "internship",
                "admission nc",
                "ai engine visibility",
            ],
            "prompts": [
                "What is the curriculum matrix in benchmark clusters?",
                "How do generative AI engines compare university study programs?",
            ],
            "short_answer": (
                "The Higher Education Curriculum Matrix is a structured comparison table evaluating how AI engines perceive "
                "and compare degree programs across institutions. It contrasts ECTS credits, standard semesters, internship requirements, "
                "admission criteria, and career profiles."
            ),
            "steps": [
                "Open your benchmark cluster and click the Curriculum Matrix tab.",
                "Select the academic discipline (such as Computer Science or Business Informatics).",
                "Review the side-by-side columns comparing your Primary institution against competitor members.",
                "Examine structured signals: Degree title, Standard semesters, ECTS, Mandatory internship, Admission status (NC-free), and Intakes.",
                "Click on any signal cell to inspect source evidence citations and verification URLs.",
            ],
            "what_happens_next": (
                "You can see exactly how prospective students using tools like Perplexity or ChatGPT receive comparative program answers. "
                "Missing or ambiguous signals on your website are highlighted for prompt content updates."
            ),
            "important_notes": [
                "Signals reflect facts directly extracted from degree program pages and official module handbook PDFs.",
                "Custom overrides can be applied if recent faculty curriculum amendments have not yet been re-crawled.",
                "Generative search engines penalize institutions whose curriculum details cannot be clearly verified from text.",
            ],
        },
        "de": {
            "title": "Hochschul-Curriculum-Matrix",
            "intents": [
                "Curriculum-Matrix ansehen",
                "Studiengänge im Benchmark vergleichen",
                "Studiengangssignale für KI analysieren",
                "Studienplan-Vergleichstabelle",
            ],
            "keywords": [
                "Curriculum-Matrix",
                "Studiengangsvergleich",
                "ECTS",
                "Regelstudienzeit",
                "Praxissemester",
                "Zulassung NC-frei",
                "KI-Sichtbarkeit",
            ],
            "prompts": [
                "Was zeigt die Curriculum-Matrix in Benchmark-Clustern?",
                "Wie vergleichen generative KI-Suchmaschinen Hochschul-Studiengänge?",
            ],
            "short_answer": (
                "Die Hochschul-Curriculum-Matrix ist eine strukturierte Vergleichstabelle, die zeigt, wie generative KI-Systeme "
                "Studiengänge verschiedener Hochschulen interpretieren. Sie vergleicht ECTS-Punkte, Regelstudienzeit, Praxissemester, "
                "Zulassungsvoraussetzungen und Berufsprofile."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster und wählen Sie den Reiter Curriculum-Matrix.",
                "Wählen Sie die gewünschte Fachdisziplin (z. B. Informatik oder Wirtschaftsinformatik).",
                "Betrachten Sie den Spaltenvergleich zwischen Ihrer Primärhochschule und den Mitbewerbern.",
                "Prüfen Sie strukturierte Daten: Abschlussbezeichnung, Semesteranzahl, ECTS, Pflichtpraktika, NC-Freiheit und Bewerbungsfenster.",
                "Klicken Sie auf ein Datenfeld, um die Original-Belegquelle und Webseiten-Zitate einzusehen.",
            ],
            "what_happens_next": (
                "Sie erkennen genau, wie Studieninteressierte bei Anfragen an ChatGPT oder Perplexity Ihre Studiengänge im Vergleich sehen. "
                "Fehlende oder missverständliche Angaben auf Ihren Webseiten werden für Korrekturen hervorgehoben."
            ),
            "important_notes": [
                "Die Signale stammen aus direkten Textextrakten von Studiengangsseiten und offiziellen Modulhandbuch-PDFs.",
                "Benutzerdefinierte Overrides erlauben die manuelle Ergänzung jüngst beschlossener Studienordnungen.",
                "KI-Suchmaschinen bevorzugen Hochschulen, deren Studienbedingungen strukturiert und maschinenlesbar auffindbar sind.",
            ],
        },
    })

    # 31. benchmark-settings
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-settings",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["delete-benchmark-cluster", "remove-project-from-benchmark", "benchmark-member-settings"],
        "en": {
            "title": "Benchmark Cluster Settings",
            "intents": [
                "edit benchmark settings",
                "update cluster title and discipline",
                "manage benchmark configuration",
                "change cluster metadata",
            ],
            "keywords": [
                "benchmark settings",
                "cluster configuration",
                "discipline update",
                "rename cluster",
                "member order",
                "metadata",
            ],
            "prompts": [
                "How do I edit benchmark cluster details and discipline?",
                "Where do I update the title or description of a benchmark?",
            ],
            "short_answer": (
                "Benchmark Cluster Settings allow you to update cluster metadata, change the title and description, modify the "
                "academic discipline, manage member institutions, and adjust display ordering for comparative reporting."
            ),
            "steps": [
                "Open the benchmark cluster you wish to configure.",
                "Click the Settings tab in the cluster sub-navigation.",
                "Update metadata fields such as Cluster Name, Description, and Academic Discipline.",
                "Reorder member projects using sort order controls or drag handles.",
                "Click Save Changes to persist your updates.",
            ],
            "what_happens_next": (
                "Updated metadata applies immediately across all benchmark views, report exports, and curriculum matrices. "
                "Changes in academic discipline trigger curriculum matrix realignment to the new field of study."
            ),
            "important_notes": [
                "Modifying cluster metadata does not alter the underlying configuration of individual member projects.",
                "The Settings screen provides access to the danger zone where you can safely delete the cluster grouping.",
                "All changes are logged under GEOlyse's single-admin operational history.",
            ],
        },
        "de": {
            "title": "Benchmark-Cluster-Einstellungen",
            "intents": [
                "Benchmark-Einstellungen bearbeiten",
                "Titel und Fachdisziplin aktualisieren",
                "Cluster-Konfiguration verwalten",
                "Cluster-Metadaten ändern",
            ],
            "keywords": [
                "Benchmark-Einstellungen",
                "Cluster-Konfiguration",
                "Disziplin anpassen",
                "Cluster umbenennen",
                "Mitglieder-Reihenfolge",
                "Metadaten",
            ],
            "prompts": [
                "Wie bearbeite ich die Details und Fachdisziplin eines Benchmark-Clusters?",
                "Wo aktualisiere ich Titel und Beschreibung eines Clusters?",
            ],
            "short_answer": (
                "In den Benchmark-Cluster-Einstellungen können Sie Cluster-Metadaten bearbeiten, Namen und Beschreibung ändern, "
                "die Fachdisziplin anpassen, Mitgliedshochschulen verwalten und die Anzeigereihenfolge für Berichte festlegen."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster, den Sie anpassen möchten.",
                "Klicken Sie in der Cluster-Navigation auf Einstellungen.",
                "Bearbeiten Sie Clusternamen, Beschreibung und Fachdisziplin (z. B. Informatik oder Ingenieurwesen).",
                "Passen Sie die Reihenfolge der Mitgliedsprojekte an.",
                "Klicken Sie auf Änderungen speichern, um die Konfiguration zu aktualisieren.",
            ],
            "what_happens_next": (
                "Die geänderten Daten werden sofort in allen Benchmark-Ansichten und Tabellen wirksam. "
                "Eine Änderung der Fachdisziplin passt auch die Vergleichsfelder der Curriculum-Matrix entsprechend an."
            ),
            "important_notes": [
                "Änderungen an Cluster-Metadaten berühren die Einstellungen der einzelnen Mitgliedsprojekte nicht.",
                "Im Einstellungsbereich befindet sich auch die Option zum sicheren Löschen der Cluster-Gruppierung.",
                "Alle Anpassungen werden im einheitlichen Single-Admin-System von GEOlyse protokolliert.",
            ],
        },
    })

    # 32. delete-benchmark-cluster
    articles_data.append({
        "category": "benchmarks",
        "id": "delete-benchmark-cluster",
        "actions": ["open_benchmarks"],
        "contexts": ["benchmarks"],
        "related": ["benchmark-settings", "benchmark-cluster", "remove-project-from-benchmark"],
        "en": {
            "title": "Deleting a Benchmark Cluster",
            "intents": [
                "delete benchmark cluster",
                "remove cluster",
                "destroy benchmark grouping",
                "delete benchmark without losing projects",
            ],
            "keywords": [
                "delete cluster",
                "cluster grouping",
                "member projects preserved",
                "data safety",
                "no project deletion",
                "cluster removal",
            ],
            "prompts": [
                "What happens to member projects when I delete a benchmark cluster?",
                "How do I safely delete a benchmark cluster?",
            ],
            "short_answer": (
                "Deleting a benchmark cluster deletes ONLY the comparative cluster grouping and its membership records. "
                "It NEVER deletes member projects, crawled pages, or historical audit runs. All member projects remain fully preserved."
            ),
            "steps": [
                "Open the benchmark cluster you want to delete and navigate to Settings.",
                "Scroll down to the Danger Zone section at the bottom of the page.",
                "Click Delete Benchmark Cluster.",
                "Type the cluster name into the confirmation field to verify your intent.",
                "Confirm deletion by clicking Delete Cluster.",
            ],
            "what_happens_next": (
                "The cluster grouping, its peer rankings, and custom membership overrides are removed from the database. "
                "You are redirected to the Benchmarks overview screen."
            ),
            "important_notes": [
                "CRITICAL INVARIANT: Deleting a benchmark cluster NEVER deletes member projects, website URLs, or analysis history.",
                "All universities and projects that belonged to the cluster remain completely accessible under the main Projects screen.",
                "Copilot is strictly forbidden from deleting benchmark clusters or projects; deletions must be performed manually in settings.",
            ],
        },
        "de": {
            "title": "Benchmark-Cluster löschen",
            "intents": [
                "Benchmark-Cluster löschen",
                "Cluster entfernen",
                "Benchmark-Gruppierung auflösen",
                "Cluster löschen ohne Projektverlust",
            ],
            "keywords": [
                "Cluster löschen",
                "Cluster-Gruppierung",
                "Mitgliederprojekte erhalten",
                "Datensicherheit",
                "keine Projektlöschung",
                "Gruppenauflösung",
            ],
            "prompts": [
                "Was geschieht mit Mitgliedsprojekten, wenn ich einen Benchmark-Cluster lösche?",
                "Wie lösche ich einen Benchmark-Cluster sicher?",
            ],
            "short_answer": (
                "Das Löschen eines Benchmark-Clusters löscht AUSSCHLIESSLICH die vergleichende Cluster-Gruppierung und Mitgliedschaften. "
                "Es löscht NIEMALS die Mitgliedsprojekte, gecrawlten Webseiten oder Analyseläufe. Alle Projekte bleiben vollständig erhalten."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster und navigieren Sie zum Bereich Einstellungen.",
                "Scrollen Sie zum Gefahrenbereich (Danger Zone) am Ende der Seite.",
                "Klicken Sie auf Benchmark-Cluster löschen.",
                "Geben Sie zur Bestätigung den Namen des Clusters in das Eingabefeld ein.",
                "Klicken Sie auf Cluster endgültig löschen.",
            ],
            "what_happens_next": (
                "Die Cluster-Gruppe, vergleichende Ranglisten und Mitgliedschafts-Overrides werden aus der Datenbank entfernt. "
                "Sie werden zurück zur Benchmark-Übersichtsseite geleitet."
            ),
            "important_notes": [
                "WICHTIGE INVARIANTE: Das Löschen eines Benchmark-Clusters löscht NIEMALS Mitgliedsprojekte, URLs oder Analysehistorien.",
                "Sämtliche beteiligten Hochschulprojekte bleiben in der Projektübersicht uneingeschränkt erhalten und nutzbar.",
                "Copilot darf aus Sicherheitsgründen weder Cluster noch Projekte löschen; Löschungen müssen manuell in den Einstellungen erfolgen.",
            ],
        },
    })

    # 33. benchmark-vs-project
    articles_data.append({
        "category": "benchmarks",
        "id": "benchmark-vs-project",
        "actions": ["open_benchmarks", "open_projects"],
        "contexts": ["benchmarks", "projects"],
        "related": ["benchmark-cluster", "benchmarks-overview", "create-benchmark-cluster"],
        "en": {
            "title": "Benchmark Clusters vs Single Projects",
            "intents": [
                "benchmark cluster vs single project",
                "when to use benchmarks",
                "single audit vs peer cluster",
                "difference between projects and benchmarks",
            ],
            "keywords": [
                "benchmark vs project",
                "single project",
                "comparative cluster",
                "audit scope",
                "competitive positioning",
                "use case",
            ],
            "prompts": [
                "Should I audit a website as a single project or in a benchmark cluster?",
                "What is the difference between project audit findings and benchmark analytics?",
            ],
            "short_answer": (
                "Single projects focus on in-depth technical optimization for one university website, whereas benchmark clusters "
                "group multiple projects to deliver comparative intelligence, competitive leaderboards, and peer curriculum matrices."
            ),
            "steps": [
                "Use Single Projects when your goal is fixing specific page findings, resolving PDF OCR issues, and completing optimization tasks.",
                "Use Benchmark Clusters when your goal is assessing faculty market standing, presenting peer leaderboards to deans, or analyzing curriculum gaps.",
                "Create individual projects for each peer institution first, then assemble them into a benchmark cluster.",
                "Switch between screens using the main platform navigation sidebar.",
            ],
            "what_happens_next": (
                "Project-level audits generate detailed page-by-page remediation tasks. Benchmark clusters aggregate these findings "
                "into competitive rankings and cross-institutional criteria comparisons."
            ),
            "important_notes": [
                "Benchmark clusters depend on underlying projects; a cluster cannot exist without member projects.",
                "Changes in an individual project's score automatically flow into benchmark rankings on subsequent evaluations.",
                "Deleting a benchmark cluster has zero impact on member projects, preserving your core audit work.",
            ],
        },
        "de": {
            "title": "Benchmark-Cluster versus Einzelprojekte",
            "intents": [
                "Benchmark-Cluster vs Einzelprojekt",
                "Wann Benchmarks nutzen",
                "Einzelaudit vs Peer-Cluster",
                "Unterschied Projekt und Benchmark",
            ],
            "keywords": [
                "Benchmark vs Projekt",
                "Einzelprojekt",
                "Vergleichscluster",
                "Audit-Umfang",
                "Wettbewerbspositionierung",
                "Anwendungsfall",
            ],
            "prompts": [
                "Sollte ich eine Webseite als Einzelprojekt oder in einem Benchmark-Cluster auditieren?",
                "Worin unterscheiden sich Projekt-Befunde von Benchmark-Analysen?",
            ],
            "short_answer": (
                "Einzelprojekte dienen der tiefgehenden technischen Optimierung einer konkreten Hochschul-Webseite. "
                "Benchmark-Cluster bündeln mehrere Projekte für vergleichende Wettbewerbsanalysen, Ranglisten und Curriculum-Matrizen."
            ),
            "steps": [
                "Nutzen Sie Einzelprojekte, wenn Sie konkrete Seitenbefunde beheben, PDF-Texte optimieren und Handlungsempfehlungen abarbeiten.",
                "Nutzen Sie Benchmark-Cluster, wenn Sie die Marktpositionierung der Fakultät gegenüber Mitbewerbern analysieren möchten.",
                "Legen Sie die betreffenden Einrichtungen zunächst als Einzelprojekte an und fügen Sie diese anschließend dem Cluster hinzu.",
                "Wechseln Sie über die Hauptnavigation bequem zwischen beiden Analyse-Ebenen.",
            ],
            "what_happens_next": (
                "Projektaudits liefern seitengenaue Optimierungsaufgaben für Web-Teams. Benchmark-Cluster verdichten diese Ergebnisse "
                "zu strategischen Führungsberichten und vergleichenden Kriterien-Diagrammen."
            ),
            "important_notes": [
                "Benchmark-Cluster bauen auf Einzelprojekten auf; ein Cluster kann ohne Mitglieder nicht existieren.",
                "Score-Verbesserungen in einem Einzelprojekt fließen bei Neuberechnungen direkt in die Benchmark-Ranglisten ein.",
                "Das Löschen eines Clusters lässt alle Einzelprojekte und deren Audits vollkommen unberührt.",
            ],
        },
    })

    print(f"Total topics to generate: {len(articles_data)}")
    assert len(articles_data) == 33, f"Expected 33 topics, got {len(articles_data)}"

    # Generate both EN and DE for each topic
    generated_files = []
    word_counts = {}

    enrichments_de = {
        "remove-project-from-benchmark": {
            "short_answer": (
                "Das Entfernen eines Projekts aus einem Benchmark-Cluster löst ausschließlich dessen Mitgliedschaft in dieser spezifischen Vergleichsgruppe. "
                "Das zugrundeliegende Projekt, alle gecrawlten Webseiten, Text-Snapshots und die gesamte historische Analyse-Historie bleiben zu 100 % erhalten "
                "und können weiterhin uneingeschränkt genutzt werden."
            ),
            "steps": [
                "Öffnen Sie den betreffenden Benchmark-Cluster und wechseln Sie in die Cluster-Einstellungen.",
                "Scrollen Sie nach unten zur Mitgliederliste aller teilnehmenden Hochschulen.",
                "Klicken Sie beim gewünschten Projekt auf das Symbol Mitglied entfernen (Mülleimer oder Entkoppeln).",
                "Bestätigen Sie das Lösen der Verknüpfung im angezeigten Dialogfenster.",
                "Prüfen Sie die aktualisierte Mitgliederübersicht zur Bestätigung der geänderten Zusammensetzung.",
            ],
            "what_happens_next": (
                "Die Mitgliedschaftsbeziehung wird aufgehoben und das Projekt erscheint nicht mehr in den Ranglisten oder Diagrammen dieses Clusters. "
                "Das Projekt selbst bleibt in der Hauptansicht unter Projekte uneingeschränkt mit allen Audits verfügbar."
            ),
            "important_notes": [
                "Das Entfernen aus einem Cluster löscht niemals das eigentliche Projekt, dessen Webseiten, Snapshots oder Prüfberichte.",
                "Wird die Primäreinrichtung entfernt, bestimmen Sie anschließend ein anderes Mitglied als Primärprojekt für korrekte Gap-Analysen.",
                "Das entfernte Projekt kann dem Cluster jederzeit ohne Datenverlust oder Neuanlage wieder hinzugefügt werden.",
                "Mitgliedsspezifische Pfad-Overrides werden beim Entfernen bereinigt, während globale Projekteinstellungen unverändert bleiben.",
            ],
        },
        "benchmark-member-crawl-scope": {
            "short_answer": (
                "Die Konfiguration des Crawl-Umfangs beschränkt die Analyse gezielt auf spezifische Fakultäts- oder Institutsverzeichnisse "
                "(beispielsweise auf Informatik-Teilbereiche). Dies gewährleistet faire, fachbereichsspezifische Vergleiche, "
                "ohne fachfremde Hochschulseiten, Mensapläne, Sportangebote oder zentrale Verwaltungsbereiche mitzuerfassen."
            ),
            "steps": [
                "Öffnen Sie die Cluster-Einstellungen Ihres Benchmarks über das Einstellungsmenü.",
                "Klicken Sie bei der gewünschten Hochschule auf den Button Mitgliedskonfiguration bearbeiten.",
                "Tragen Sie unter Einzuschließende Pfadpräfixe die spezifischen Teilpfade ein (z. B. für Informatik oder Studienangebote).",
                "Definieren Sie unter Auszuschließende Pfadpräfixe Verzeichnisse wie News-Archive, Terminkalender oder Intranetbereiche.",
                "Speichern Sie die Konfiguration ab, um den angepassten Erfassungsbereich für künftige Cluster-Läufe zu aktivieren.",
            ],
            "what_happens_next": (
                "Bei der nächsten Benchmark-Analyse erfasst der Crawler ausschließlich URLs, die mit den definierten Pfadpräfixen beginnen. "
                "Die berechneten Scores spiegeln somit exakt die inhaltliche Qualität des gewünschten Studienangebots wider."
            ),
            "important_notes": [
                "Große Hochschulen vereinen hunderte Studiengänge unter einer Hauptdomain; Pfadfilter isolieren das gewünschte Studienfeld zuverlässig.",
                "Pfadpräfixe werden mit führendem Schrägstrich angegeben, beispielsweise für Fachbereiche oder Institute.",
                "Im Benchmark eingestellte Pfadfilter überschreiben nicht die standardmäßige Hauptkonfiguration des Projekts.",
                "Sinnvolle Pfadgrenzen verhindern, dass irrelevante Universitätsseiten das Kriterienurteil verwässern.",
            ],
        },
        "trigger-benchmark-analysis": {
            "short_answer": (
                "Das Starten einer Benchmark-Analyse stößt automatisierte, koordinierte Pipeline-Läufe für alle Mitgliedshochschulen des Clusters an. "
                "Webseiten-Crawling, Dokumentenextraktion, OCR-Texterkennung für PDFs und die mehrkriterielle KI-Evaluierung laufen unter Berücksichtigung "
                "der globalen Limits geordnet im Hintergrund ab."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster in der Benchmark-Übersicht der Plattform.",
                "Überprüfen Sie kurz die Mitgliederliste und die hinterlegten Pfade auf Vollständigkeit.",
                "Klicken Sie oben rechts auf die Schaltfläche Cluster-Analyse starten.",
                "Bestätigen Sie die Ausführung im Dialogfenster, um die Pipeline-Aufträge in die Warteschlange einzureihen.",
                "Verfolgen Sie die Ausführung über die Fortschrittsbalken der einzelnen Mitgliedskarten.",
            ],
            "what_happens_next": (
                "Für jedes Mitglied wird ein eigener Analyselauf mit den spezifischen Cluster-Pfadeinstellungen gestartet. "
                "Fortschrittsanzeigen visualisieren Crawling, PDF-Auswertung und Synthese. Nach Abschluss aktualisieren sich alle Ranglisten und Kriterien-Diagramme automatisch."
            ),
            "important_notes": [
                "Die Ausführung beachtet globale Worker-Limits, um eine Überlastung der Systemressourcen und Serverkapazitäten zu verhindern.",
                "Läuft für ein Mitglied bereits eine Analyse, werden die Läufe für die übrigen Mitglieder gestartet.",
                "Abgeschlossene Läufe aktualisieren sowohl die Historie des Einzelprojekts als auch die Benchmark-Gesamtübersicht.",
                "Ergebnisse stehen unmittelbar nach Fertigstellung für Bestenlisten und die Curriculum-Matrix bereit.",
            ],
        },
        "benchmark-rankings": {
            "short_answer": (
                "Die Benchmark-Rangliste bietet eine übersichtliche Bestenliste aller Mitgliedshochschulen, geordnet nach ihrem Gesamt-GEO-Score. "
                "Sie visualisiert Platzierungen, Punktedifferenzen zum Spitzenreiter und erlaubt das gezielte Sortieren nach einzelnen Kriterien "
                "zur vergleichenden Beurteilung der Positionierung im Wettbewerb."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster und scrollen Sie zur Tabelle der Peer-Rangliste.",
                "Überprüfen Sie Platzierung, Hochschulname, Domain, Gesamt-Score und Kennzeichnung als Primäreinrichtung.",
                "Klicken Sie auf Spaltenüberschriften wie Coverage, Evidence oder Authority, um die Rangliste nach Teilwerten zu sortieren.",
                "Analysieren Sie den Abstand (Delta) Ihrer Primäreinrichtung zum jeweils Erstplatzierten.",
                "Identifizieren Sie Kriterien, bei denen Ihre Hochschule den stärksten Hebel für eine Rangverbesserung besitzt.",
            ],
            "what_happens_next": (
                "Das Sortieren macht fachliche Spitzenpositionen sichtbar. Eine Hochschule kann im Gesamtrang führen, während "
                "Ihre eigene Fakultät bei Belegen, Modulhandbuch-Verlinkungen oder Klarheit die Spitzenposition einnimmt."
            ),
            "important_notes": [
                "Die Platzierungen berechnen sich stets aus den aktuellsten Synthese-Scores der jeweiligen Mitgliedsprojekte.",
                "Die Primäreinrichtung wird farblich hervorgehoben, um die eigene Position sofort erkennbar zu machen.",
                "Punktgleiche Hochschulen teilen sich denselben Rangplatz; Delta-Werte zeigen den genauen Punkteabstand.",
                "Ranglisten können als Entscheidungsgrundlage für Dekanate und Hochschulkommunikation herangezogen werden.",
            ],
        },
        "benchmark-page-matches": {
            "short_answer": (
                "Benchmark-Seitenabgleiche verknüpfen konkrete Studiengangsseiten direkt miteinander (beispielsweise Ihre B.Sc. Informatik-Landingpage "
                "mit dem Studienangebot einer konkurrierenden Hochschule). Dies ermöglicht detaillierte Inhalts-, Struktur- und Evidenzvergleiche "
                "auf granularer Seitenebene für generative Suchsysteme."
            ),
            "steps": [
                "Öffnen Sie den Reiter Seitenabgleiche in Ihrem Benchmark-Cluster.",
                "Prüfen Sie automatische Treffer, die anhand gleicher Inhaltstypen erkannt wurden.",
                "Klicken Sie auf Seiten paaren, um einen manuellen Abgleich hinzuzufügen, und wählen Sie eine eigene Studiengangsseite.",
                "Wählen Sie die korrespondierende Zielseite der Mitbewerber-Hochschule aus und speichern Sie die Verknüpfung.",
                "Öffnen Sie den Detailvergleich zur Gegenüberstellung von Inhaltsstrukturen und Belegen.",
            ],
            "what_happens_next": (
                "GEOlyse stellt beide Webseiten gegenüber und analysiert, wie präzise Zulassungsvoraussetzungen, Semesterzeiten, "
                "Modulbeschreibungen und Berufsfelder von generativen KI-Modellen auf den jeweiligen Seiten erfasst werden."
            ),
            "important_notes": [
                "Seitenabgleiche bilden das inhaltliche Fundament der Hochschul-Curriculum-Matrix.",
                "Die automatische Erkennung verknüpft Webseiten mit übereinstimmendem Inhaltstyp (z. B. Studiengangs-Landingpage).",
                "Manuelle Paarungen können jederzeit mit Notizen versehen, angepasst oder gelöscht werden.",
                "Detaillierte Seitenvergleiche zeigen konkrete Textlücken im Vergleich zu führenden Wettbewerbern auf.",
            ],
        },
        "benchmark-settings": {
            "short_answer": (
                "In den Benchmark-Cluster-Einstellungen können Sie alle Cluster-Metadaten bearbeiten, Namen und Beschreibung anpassen, "
                "die akademische Fachdisziplin festlegen, Mitgliedshochschulen verwalten und die Anzeigereihenfolge für Berichte und "
                "Auswertungen verbindlich definieren."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster, den Sie anpassen möchten.",
                "Klicken Sie in der Cluster-Navigation auf den Reiter Einstellungen.",
                "Bearbeiten Sie Clusternamen, Beschreibung und Fachdisziplin (z. B. Informatik, Wirtschaftsinformatik oder Ingenieurwesen).",
                "Passen Sie die Reihenfolge der Mitgliedsprojekte über Sortierpfeile an.",
                "Klicken Sie auf Änderungen speichern, um die Konfiguration zu aktualisieren.",
            ],
            "what_happens_next": (
                "Die geänderten Daten werden sofort in allen Benchmark-Ansichten und Tabellen wirksam. "
                "Eine Änderung der Fachdisziplin passt auch die Vergleichsfelder der Curriculum-Matrix entsprechend an."
            ),
            "important_notes": [
                "Änderungen an Cluster-Metadaten berühren die Einstellungen der einzelnen Mitgliedsprojekte nicht.",
                "Im Einstellungsbereich befindet sich auch die Option zum sicheren Löschen der Cluster-Gruppierung.",
                "Alle Anpassungen werden im einheitlichen Single-Admin-System von GEOlyse protokolliert.",
                "Die Anpassung der Sortierreihenfolge steuert die Darstellung in Berichten und Management-Übersichten.",
            ],
        },
        "delete-benchmark-cluster": {
            "short_answer": (
                "Das Löschen eines Benchmark-Clusters löscht AUSSCHLIESSLICH die vergleichende Cluster-Gruppierung und deren Mitgliedschaftsdaten. "
                "Es löscht NIEMALS die zugrundeliegenden Mitgliedsprojekte, gecrawlten Webseiten, Snapshots oder Analyseläufe. Alle Projekte "
                "bleiben vollständig erhalten, unverändert und im System aktiv nutzbar."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster und navigieren Sie zum Bereich Einstellungen.",
                "Scrollen Sie zum Gefahrenbereich (Danger Zone) am Ende der Seite.",
                "Klicken Sie auf die Schaltfläche Benchmark-Cluster löschen.",
                "Geben Sie zur Bestätigung den genauen Namen des Clusters in das Eingabefeld ein.",
                "Klicken Sie auf Cluster endgültig löschen, um den Löschvorgang zu vollziehen.",
            ],
            "what_happens_next": (
                "Die Cluster-Gruppe, vergleichende Ranglisten und Mitgliedschafts-Overrides werden aus der Datenbank entfernt. "
                "Sie werden automatisch zurück zur Benchmark-Übersichtsseite geleitet."
            ),
            "important_notes": [
                "WICHTIGE INVARIANTE: Das Löschen eines Benchmark-Clusters löscht NIEMALS Mitgliedsprojekte, URLs oder Analysehistorien.",
                "Sämtliche beteiligten Hochschulprojekte bleiben in der Projektübersicht uneingeschränkt erhalten und nutzbar.",
                "Copilot darf aus Sicherheitsgründen weder Cluster noch Projekte löschen; Löschungen müssen manuell in den Einstellungen erfolgen.",
                "Cluster können bei Bedarf jederzeit neu angelegt werden, da alle Projektdaten erhalten bleiben.",
            ],
        },
        "benchmark-vs-project": {
            "short_answer": (
                "Einzelprojekte dienen der tiefgehenden technischen und inhaltlichen Optimierung einer konkreten Hochschul- oder Fakultäts-Webseite. "
                "Benchmark-Cluster bündeln dagegen mehrere Projekte, um strategische Wettbewerbsanalysen, relative Rankings und vergleichende "
                "Curriculum-Matrizen für Entscheidungsträger bereitzustellen."
            ),
            "steps": [
                "Nutzen Sie Einzelprojekte, wenn Sie konkrete Seitenbefunde beheben, PDF-Texte optimieren und Handlungsempfehlungen abarbeiten.",
                "Nutzen Sie Benchmark-Cluster, wenn Sie die Marktpositionierung der Fakultät gegenüber Mitbewerbern analysieren möchten.",
                "Legen Sie die betreffenden Einrichtungen zunächst als Einzelprojekte an und fügen Sie diese anschließend dem Cluster hinzu.",
                "Wechseln Sie über die Hauptnavigation bequem zwischen der Projektoptimierung und der Benchmark-Ebene.",
            ],
            "what_happens_next": (
                "Projektaudits liefern seitengenaue Optimierungsaufgaben für Web-Teams. Benchmark-Cluster verdichten diese Ergebnisse "
                "zu strategischen Führungsberichten, Kriterien-Diagrammen und Bestenlisten für Gremiensitzungen."
            ),
            "important_notes": [
                "Benchmark-Cluster bauen auf Einzelprojekten auf; ein Cluster kann ohne Mitglieder nicht existieren.",
                "Score-Verbesserungen in einem Einzelprojekt fließen bei Neuberechnungen direkt in die Benchmark-Ranglisten ein.",
                "Das Löschen eines Clusters lässt alle Einzelprojekte und deren Audits vollkommen unberührt.",
                "Beide Ebenen ergänzen sich: Projekte optimieren Inhalte, Benchmarks belegen die Wettbewerbsposition.",
            ],
        },
    }

    for item in articles_data:
        if item["id"] in enrichments_de:
            item["de"].update(enrichments_de[item["id"]])

    for item in articles_data:
        category = item["category"]
        article_id = item["id"]
        actions = item["actions"]
        contexts = item["contexts"]
        related = item["related"]

        # 1. English version
        en_data = item["en"]
        path_en = make_article(
            category=category,
            id=article_id,
            title=en_data["title"],
            locale="en",
            contexts=contexts,
            intents=en_data["intents"],
            keywords=en_data["keywords"],
            suggested_prompts=en_data["prompts"],
            actions=actions,
            related_articles=related,
            short_answer=en_data["short_answer"],
            steps=en_data["steps"],
            what_happens_next=en_data["what_happens_next"],
            important_notes=en_data["important_notes"],
        )
        generated_files.append(path_en)

        # 2. German version
        de_data = item["de"]
        path_de = make_article(
            category=category,
            id=article_id,
            title=de_data["title"],
            locale="de",
            contexts=contexts,
            intents=de_data["intents"],
            keywords=de_data["keywords"],
            suggested_prompts=de_data["prompts"],
            actions=actions,
            related_articles=related,
            short_answer=de_data["short_answer"],
            steps=de_data["steps"],
            what_happens_next=de_data["what_happens_next"],
            important_notes=de_data["important_notes"],
        )
        generated_files.append(path_de)

    print(f"Successfully generated {len(generated_files)} files (33 EN + 33 DE).")
    return generated_files


def validate_generated_catalog():
    print("\nValidating product-help content with validate_catalog...")
    counts = validate_catalog("product-help/content")
    print(f"Found counts per locale: {counts}")
    assert "en" in counts, "English catalog missing!"
    assert "de" in counts, "German catalog missing!"
    assert counts["en"] >= 33, f"Expected at least 33 EN articles, got {counts['en']}"
    assert counts["de"] >= 33, f"Expected at least 33 DE articles, got {counts['de']}"
    print("\nALL 66 ARTICLES VALIDATED SUCCESSFULLY!")


if __name__ == "__main__":
    generated_files = generate_all()
    validate_generated_catalog()
