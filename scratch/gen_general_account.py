from __future__ import annotations

import sys
from pathlib import Path

# Ensure scratch and repo root are in python path
repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root))

from scratch.builder_utils import make_article, validate_catalog

def build_body(short_answer: str, steps: list[str], what_happens_next: str, important_notes: list[str]) -> str:
    lines = [
        "## Short answer",
        "",
        short_answer.strip(),
        "",
        "## Steps",
        "",
    ]
    for i, step in enumerate(steps, 1):
        lines.append(f"{i}. {step.strip()}")
    lines.extend([
        "",
        "## What happens next?",
        "",
        what_happens_next.strip(),
        "",
        "## Important notes",
        "",
    ])
    for note in important_notes:
        lines.append(f"- {note.strip()}")
    return "\n".join(lines)

ARTICLES_DATA = [
    # -------------------------------------------------------------------------
    # 1. welcome
    # -------------------------------------------------------------------------
    {
        "id": "welcome",
        "category": "general",
        "contexts": ["global"],
        "actions": ["open_dashboard", "open_create_project"],
        "related_articles": ["product-overview", "platform-navigation", "dashboard-overview"],
        "en": {
            "title": "Welcome to GEOlyse",
            "intents": [
                "getting started with geolyse",
                "what to do first in geolyse",
                "welcome guide",
                "how to start using geolyse",
            ],
            "keywords": ["onboarding", "welcome", "getting started", "first steps", "dashboard overview"],
            "suggested_prompts": [
                "How do I get started with GEOlyse?",
                "What should I do first after logging in?",
            ],
            "short_answer": "GEOlyse is an AI search visibility and Generative Engine Optimization (GEO) platform that analyzes how generative AI engines discover, interpret, and cite your website and academic documents.",
            "steps": [
                "Open the Dashboard from the primary navigation to inspect your global portfolio health.",
                "Navigate to Projects to review existing tracked domains or initiate a new audit.",
                "Select Create project to register a website domain with root URL, path filters, and crawl depth settings.",
                "Launch an automated audit run to crawl eligible web pages and PDF documents through the five-stage evaluation pipeline.",
                "Inspect the composite GEO Score, criterion breakdowns, and prioritized recommendations generated for your website.",
            ],
            "what_happens_next": "Once your project is created and analyzed, GEOlyse evaluates content against the 6 canonical criteria. Results, page findings, linked PDF analyses, and actionable remediation tasks will appear across your project tabs.",
            "important_notes": [
                "GEOlyse utilizes a single-admin authentication model designed for focused institutional and enterprise web governance.",
                "Initial crawl and multi-criteria evaluation time depends on site size, PDF volume, and OCR processing requirements.",
                "You can open the contextual Copilot drawer from any screen for immediate guidance and documentation lookup.",
            ],
        },
        "de": {
            "title": "Willkommen bei GEOlyse",
            "intents": [
                "erste schritte in geolyse",
                "was tun nach dem login",
                "willkommensleitfaden geolyse",
                "geolyse einstieg und ueberblick",
            ],
            "keywords": ["onboarding", "willkommen", "erste schritte", "plattformuebersicht", "einstieg"],
            "suggested_prompts": [
                "Wie starte ich mit GEOlyse?",
                "Was sollte ich als Erstes nach der Anmeldung tun?",
            ],
            "short_answer": "GEOlyse ist eine Analyseplattform für Generative Engine Optimization (GEO), die untersucht, wie generative KI-Suchmaschinen Ihre Webseiten und Dokumente erfassen, interpretieren und zitieren.",
            "steps": [
                "Öffnen Sie das Dashboard über die Hauptnavigation, um den Gesamtzustand Ihres Portfolios einzusehen.",
                "Wechseln Sie zu Projekte, um bestehende Domains zu prüfen oder ein neues Audit zu starten.",
                "Klicken Sie auf Projekt erstellen, um eine Webpräsenz mit Basis-URL, Pfadregeln und Crawltiefe anzulegen.",
                "Starten Sie den automatisierten Analyselauf, um Webseiten und verlinkte PDF-Dokumente durch die fünfstufige Pipeline zu verarbeiten.",
                "Prüfen Sie den berechneten GEO-Score, die Kriterienbewertungen und die priorisierten Handlungsempfehlungen.",
            ],
            "what_happens_next": "Nach dem Anlegen und Starten des Audits analysiert die Pipeline Ihre Inhalte anhand der 6 kanonischen Kriterien. Alle Ergebnisse, Einzelseitenbefunde und Optimierungsaufgaben erscheinen strukturiert in den Projektreitern.",
            "important_notes": [
                "GEOlyse verwendet ein Single-Admin-Modell ohne Mandantentrennung oder komplexe Rollenhierarchien.",
                "Die Analysedauer variiert je nach Domainumfang, Anzahl der PDF-Dateien und erforderlicher Texterkennung per OCR.",
                "Über das integrierte Copilot-Bedienfeld können Sie jederzeit kontextbezogene Unterstützung und Dokumentationsauszüge abrufen.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 2. product-overview
    # -------------------------------------------------------------------------
    {
        "id": "product-overview",
        "category": "general",
        "contexts": ["global"],
        "actions": ["open_dashboard", "open_projects"],
        "related_articles": ["welcome", "geo-and-generative-engine-optimization", "data-and-analysis-lifecycle"],
        "en": {
            "title": "Platform Architecture and Product Overview",
            "intents": [
                "understand geolyse platform architecture",
                "how geolyse evaluates websites",
                "product features and workflow overview",
                "end to end geolyse capabilities",
            ],
            "keywords": ["architecture", "product overview", "capabilities", "workflow", "evaluation pipeline", "scoring"],
            "suggested_prompts": [
                "What are the core capabilities of GEOlyse?",
                "How does GEOlyse evaluate websites for AI search engines?",
            ],
            "short_answer": "GEOlyse is an enterprise audit platform engineered to measure and optimize website visibility across generative AI answer engines such as ChatGPT, Perplexity, and Gemini.",
            "steps": [
                "Data Ingestion: The platform crawls web pages and downloads linked PDF assets according to configured host boundaries and path rules.",
                "Extraction and OCR: HTML markup is normalized into clean text while PDF documents undergo structural text parsing and OCR extraction.",
                "Multi-Criteria LLM Evaluation: Content is systematically scored across the 6 canonical criteria (Coverage, Evidence, Coherence, Clarity, Authority, Citation).",
                "Synthesis and Scoring: Individual page and document scores roll up into composite GEO Scores, identifying specific thematic gaps.",
                "Actionable Governance: Actionable recommendations and exportable PDF audit reports provide concrete remediation guidance.",
            ],
            "what_happens_next": "Audit results populate the project views, providing visibility distributions, criteria radars, citation breakdowns, and global task trackers for continuous optimization.",
            "important_notes": [
                "All scoring is deterministic and grounded in empirical criteria tailored for generative engine citation behavior.",
                "Benchmark clusters allow comparative competitive analyses across multiple institutional domains without altering underlying project records.",
                "Copilot operates under strict safety boundaries and cannot modify credentials or delete project data.",
            ],
        },
        "de": {
            "title": "Plattformarchitektur und Produktübersicht",
            "intents": [
                "geolyse plattformarchitektur verstehen",
                "wie geolyse websites bewertet",
                "produktuebersicht und workflow",
                "funktionen von geolyse im ueberblick",
            ],
            "keywords": ["architektur", "produktuebersicht", "funktionen", "workflow", "evaluierungspipeline", "bewertung"],
            "suggested_prompts": [
                "Welche Kernfunktionen bietet GEOlyse?",
                "Wie bewertet GEOlyse Websites fuer KI-Suchmaschinen?",
            ],
            "short_answer": "GEOlyse ist eine Auditplattform, die die Sichtbarkeit von Webinhalten in generativen KI-Antwortmaschinen wie ChatGPT, Perplexity und Gemini misst und optimiert.",
            "steps": [
                "Datenerfassung: Die Plattform crawlt Webseiten und lädt verknüpfte PDF-Dokumente gemäß definierter Host- und Pfadregeln herunter.",
                "Extraktion und OCR: HTML-Quelltexte werden bereinigt und strukturiert, während PDF-Dateien durch Textextraktion und OCR erschlossen werden.",
                "KI-Kriterienbewertung: Jeder Inhalt wird anhand der 6 kanonischen Kriterien (Coverage, Evidence, Coherence, Clarity, Authority, Citation) analysiert.",
                "Synthese und Score: Einzelergebnisse aggregieren sich zu einem ganzheitlichen GEO-Score mit detaillierten Signalanalysen.",
                "Optimierung und Berichte: Priorisierte Aufgaben und exportierbare PDF-Prüfberichte leiten redaktionelle Verbesserungen gezielt an.",
            ],
            "what_happens_next": "Die Auditergebnisse werden in den Projektbereichen visualisiert, inklusive Kriterienradaren, Zitationsanalysen und dem globalen Aufgaben-Dashboard für kontinuierliche Qualitätssicherung.",
            "important_notes": [
                "Sämtliche Bewertungen basieren auf standardisierten Kriterien, die das Zitationsverhalten moderner Sprachmodelle widerspiegeln.",
                "Benchmark-Cluster ermöglichen vergleichende Analysen über mehrere Domains hinweg, ohne deren Projektdaten zu verändern.",
                "Copilot unterliegt strengen Sicherheitsgrenzen und kann weder Zugangsdaten ändern noch Projekte löschen.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 3. platform-navigation
    # -------------------------------------------------------------------------
    {
        "id": "platform-navigation",
        "category": "general",
        "contexts": ["global"],
        "actions": ["open_dashboard", "open_projects", "open_account"],
        "related_articles": ["dashboard-overview", "admin-access", "welcome"],
        "en": {
            "title": "Navigating the GEOlyse Platform",
            "intents": [
                "how to navigate the geolyse platform",
                "switching between global and project views",
                "where to find navigation controls and menus",
                "using the sidebar and header navigation",
            ],
            "keywords": ["navigation", "sidebar", "header", "workspace switch", "project scope", "global scope"],
            "suggested_prompts": [
                "How do I navigate between different sections in GEOlyse?",
                "How do I switch between the global dashboard and a specific project?",
            ],
            "short_answer": "Navigation in GEOlyse is organized through a persistent primary sidebar, contextual top header breadcrumbs, and scope switchers connecting global administration with project-specific audits.",
            "steps": [
                "Use the primary sidebar to access global hubs: Dashboard, Projects, Benchmarks, Tasks, and Account.",
                "Click Projects and select any domain to enter that project's scoped workspace.",
                "In project scope, navigate secondary tabs: Overview, Settings, History, GEO Score, Recommendations, Reports, and Research.",
                "Use the top breadcrumb bar or sidebar icon to return to the global dashboard scope at any time.",
                "Open the Copilot drawer from the top-right header button on any screen for contextual assistance.",
            ],
            "what_happens_next": "Navigating into a project updates the active scope, focusing all metrics, research findings, and Copilot queries exclusively on the selected website.",
            "important_notes": [
                "Global navigation items are always visible regardless of the active project or benchmark context.",
                "Protected administrative tools (AI Pipeline and Site Fetch) are accessible from the navigation when logged in as administrator.",
                "The interface remembers your active locale and screen preferences across browser navigation.",
            ],
        },
        "de": {
            "title": "Navigation auf der GEOlyse-Plattform",
            "intents": [
                "navigation auf der geolyse plattform",
                "wechseln zwischen globaler und projektansicht",
                "bedienelemente und menues finden",
                "seitenleiste und kopfzeile verwenden",
            ],
            "keywords": ["navigation", "seitenleiste", "kopfzeile", "bereichswechsel", "projektbereich", "globaler bereich"],
            "suggested_prompts": [
                "Wie navigiere ich zwischen den Bereichen in GEOlyse?",
                "Wie wechsle ich vom globalen Dashboard in ein Projekt?",
            ],
            "short_answer": "Die Navigation in GEOlyse erfolgt über eine permanente Hauptseitenleiste, Breadcrumb-Pfade in der Kopfzeile und intuitive Bereichswechsel zwischen globaler Verwaltung und Projektaudits.",
            "steps": [
                "Nutzen Sie die Hauptseitenleiste, um globale Bereiche anzusteuern: Dashboard, Projekte, Benchmarks, Aufgaben und Konto.",
                "Wählen Sie unter Projekte eine gewünschte Domain aus, um in den Projektarbeitsbereich zu wechseln.",
                "Nutzen Sie im Projekt die sekundären Reiter: Übersicht, Einstellungen, Historie, GEO-Score, Empfehlungen, Berichte und Recherche.",
                "Über die Breadcrumbs in der Kopfzeile oder das Dashboard-Symbol gelangen Sie jederzeit zurück in den globalen Bereich.",
                "Klicken Sie auf das Copilot-Symbol oben rechts, um das Hilfe- und Assistenzbedienfeld seitlich einzublenden.",
            ],
            "what_happens_next": "Beim Wechsel in ein Projekt passt sich der Kontext an, sodass Metriken, Forschungsdaten und Copilot-Anfragen gezielt auf diese Domain fokussiert werden.",
            "important_notes": [
                "Die globalen Navigationspunkte bleiben in allen Ansichten und Kontexten konsistent erreichbar.",
                "Administrative Werkzeuge wie KI-Pipeline und Site-Fetch stehen nach erfolgreicher Administratoranmeldung zur Verfügung.",
                "Die gewählte Spracheinstellung (Deutsch oder Englisch) bleibt über die gesamte Sitzung hinweg gespeichert.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 4. dashboard-overview
    # -------------------------------------------------------------------------
    {
        "id": "dashboard-overview",
        "category": "general",
        "contexts": ["global", "dashboard"],
        "actions": ["open_dashboard"],
        "related_articles": ["dashboard-customization", "platform-navigation", "welcome"],
        "en": {
            "title": "Global Dashboard Overview",
            "intents": [
                "understand global dashboard metrics",
                "view platform status on dashboard",
                "how to use the main dashboard",
                "global portfolio score monitoring",
            ],
            "keywords": ["dashboard", "portfolio overview", "average score", "metrics", "recent runs", "quick actions"],
            "suggested_prompts": [
                "What metrics are shown on the global dashboard?",
                "How do I interpret the portfolio health indicators?",
            ],
            "short_answer": "The Global Dashboard serves as the command center of GEOlyse, aggregating high-level metrics across all tracked projects, recent pipeline runs, and portfolio health trends.",
            "steps": [
                "Select Dashboard in the main navigation to access the default portfolio layout.",
                "Review the Portfolio Summary card displaying total active projects, crawled URLs, and analyzed PDF documents.",
                "Examine the Average GEO Score gauge to evaluate aggregate performance across the 6 canonical evaluation criteria.",
                "Inspect the Recent Activity card for real-time status updates on queued, running, or completed audit pipelines.",
                "Check the High Priority Tasks widget to identify pressing optimization opportunities across your domain portfolio.",
            ],
            "what_happens_next": "Clicking any project card or recent run row immediately navigates directly to that project's detailed audit results or analysis run log.",
            "important_notes": [
                "Metrics refresh automatically upon completion of background pipeline runs.",
                "The dashboard layout is fully customizable using the Edit Mode toggle and modular widget catalog.",
                "Empty states guide you to create your first project if no domains are currently being tracked.",
            ],
        },
        "de": {
            "title": "Übersicht des globalen Dashboards",
            "intents": [
                "metriken auf dem globalen dashboard verstehen",
                "plattformstatus im dashboard einsehen",
                "hauptdashboard effektiv nutzen",
                "ueberwachung des gesamten portfolios",
            ],
            "keywords": ["dashboard", "portfolio", "durchschnittsscore", "metriken", "letzte laeufe", "schnellzugriff"],
            "suggested_prompts": [
                "Welche Kennzahlen zeigt das globale Dashboard?",
                "Wie interpretiere ich die Statusanzeigen des Portfolios?",
            ],
            "short_answer": "Das globale Dashboard ist die zentrale Steuerzentrale in GEOlyse. Es bündelt übergreifende Kennzahlen aller Projekte, aktuelle Analyseläufe und den Gesamtzustand des Portfolios.",
            "steps": [
                "Wählen Sie Dashboard in der Hauptnavigation, um die standardmäßige Portfolioansicht aufzurufen.",
                "Prüfen Sie die Portfolio-Zusammenfassung mit der Gesamtzahl aktiver Projekte, gecrawlter Seiten und analysierter PDFs.",
                "Analysieren Sie den Durchschnittlichen GEO-Score zur Bewertung der Leistung über alle 6 kanonischen Kriterien hinweg.",
                "Überprüfen Sie die Letzten Aktivitäten, um den Status laufender, wartender oder abgeschlossener Pipelines zu verfolgen.",
                "Beachten Sie das Widget Wichtige Aufgaben, um dringende Optimierungsmaßnahmen schnell zu identifizieren.",
            ],
            "what_happens_next": "Ein Klick auf ein Projekt oder eine Aktivitätszeile führt Sie direkt in die Detailansicht des jeweiligen Audits oder der Pipeline-Historie.",
            "important_notes": [
                "Sämtliche Kennzahlen aktualisieren sich automatisch, sobald neue Analyseläufe abgeschlossen werden.",
                "Die Anordnung und Auswahl der Widgets lässt sich über den Bearbeitungsmodus flexibel anpassen.",
                "Wenn noch keine Projekte angelegt sind, führt ein Einrichtungsassistent durch die Erstellung der ersten Domain.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 5. dashboard-customization
    # -------------------------------------------------------------------------
    {
        "id": "dashboard-customization",
        "category": "general",
        "contexts": ["global", "dashboard"],
        "actions": ["open_dashboard"],
        "related_articles": ["dashboard-overview", "platform-navigation"],
        "en": {
            "title": "Customizing Dashboard Layouts and Widgets",
            "intents": [
                "how to customize dashboard widgets",
                "toggle edit mode on dashboard",
                "resize and reorder dashboard cards",
                "add and remove dashboard widgets",
            ],
            "keywords": ["customization", "edit mode", "widgets", "drag and drop", "resize", "localstorage", "layout"],
            "suggested_prompts": [
                "How do I add or remove widgets on my dashboard?",
                "How does dashboard layout saving work?",
            ],
            "short_answer": "GEOlyse provides a dynamic CustomizableDashboard engine that lets administrators tailor card layouts, widget selections, and dimensions across global, project, and benchmark scopes.",
            "steps": [
                "Click the Edit Mode toggle button located in the top-right header of any customizable dashboard screen.",
                "Reorder cards by dragging and dropping them to desired grid coordinates using the card grab handles.",
                "Resize cards along width and height dimensions using interactive 2D corner drag handles to adjust span.",
                "Click Add Widget to open the widget selection modal and choose from available metric, chart, or list cards.",
                "Remove unwanted cards using the trash icon on the widget frame, then click Done to save your changes.",
            ],
            "what_happens_next": "Your layout configuration is immediately saved to browser localStorage scoped to the active view (Global Dashboard, Project Overview, or Benchmark view), preserving your arrangement across sessions.",
            "important_notes": [
                "Dashboard customization state is saved per browser in localStorage; clearing browser site storage resets layouts to factory defaults.",
                "Each operational scope maintains an independent layout, allowing distinct widget configurations for global and project views.",
                "Built-in reset controls allow you to restore the canonical default dashboard arrangement at any time with a single click.",
            ],
        },
        "de": {
            "title": "Dashboard-Layouts und Widgets anpassen",
            "intents": [
                "dashboard widgets anpassen",
                "bearbeitungsmodus im dashboard aktivieren",
                "dashboard karten in groesse anpassen und verschieben",
                "widgets hinzufuegen und entfernen",
            ],
            "keywords": ["anpassung", "bearbeitungsmodus", "widgets", "drag and drop", "groessenaenderung", "localstorage", "layout"],
            "suggested_prompts": [
                "Wie kann ich Widgets im Dashboard hinzufuegen oder entfernen?",
                "Wie werden Layout-Aenderungen im Dashboard gespeichert?",
            ],
            "short_answer": "GEOlyse verfügt über ein flexibles CustomizableDashboard-System, mit dem Administratoren Widget-Auswahl, 2D-Größen und Rasteranordnungen für globale, Projekt- und Benchmark-Ansichten individuell anpassen können.",
            "steps": [
                "Klicken Sie oben rechts im Dashboard auf die Schaltfläche Bearbeitungsmodus.",
                "Verschieben Sie Widgets per Drag-and-Drop an die gewünschte Position im Raster.",
                "Ändern Sie die 2D-Dimensionen einer Karte durch Ziehen an den Eck- und Randanfassern für Breite und Höhe.",
                "Klicken Sie auf Widget hinzufügen, um den Auswahldialog zu öffnen und neue Metrik-, Diagramm- oder Aufgabenkarten einzufügen.",
                "Entfernen Sie nicht benötigte Karten über das Mülleimer-Symbol und klicken Sie auf Fertig, um die Bearbeitung abzuschließen.",
            ],
            "what_happens_next": "Das konfigurierte Layout wird direkt im browserseitigen localStorage gespeichert und bleibt für den jeweiligen Bereich (Global, Projekt oder Benchmark) dauerhaft erhalten.",
            "important_notes": [
                "Die Layout-Speicherung erfolgt lokal im Browser (localStorage); das Löschen von Websitedaten setzt die Ansicht auf den Standard zurück.",
                "Jeder Bereich verwaltet ein separates Layout, sodass Projektübersichten unabhängig vom globalen Dashboard gestaltet werden können.",
                "Über eine Zurücksetzen-Funktion lässt sich die standardmäßige Werksanordnung der Widgets jederzeit wiederherstellen.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 6. glossary
    # -------------------------------------------------------------------------
    {
        "id": "glossary",
        "category": "general",
        "contexts": ["global"],
        "actions": ["open_dashboard"],
        "related_articles": ["geo-and-generative-engine-optimization", "product-overview", "data-and-analysis-lifecycle"],
        "en": {
            "title": "GEOlyse Glossary of Key Terminology",
            "intents": [
                "what do terms mean in geolyse",
                "definitions of evaluation criteria and metrics",
                "geolyse key terms glossary",
                "what is generative engine optimization",
            ],
            "keywords": ["glossary", "definitions", "criteria", "crawl depth", "run id", "benchmark cluster", "geo score"],
            "suggested_prompts": [
                "What are the 6 canonical evaluation criteria?",
                "What is the definition of Crawl Depth and Run ID?",
            ],
            "short_answer": "This canonical glossary defines fundamental concepts, evaluation criteria, and operational terminology used throughout the GEOlyse platform.",
            "steps": [
                "Generative Engine Optimization (GEO): The practice of structuring, backing, and formatting web content so generative AI engines accurately discover, synthesize, and cite it.",
                "The 6 Canonical Criteria: Coverage (answering user intent), Evidence (verifiable data and empirical facts), Coherence (logical progression), Clarity (readability and formatting), Authority (institutional credentials), and Citation (structured references and source attribution).",
                "Crawl Depth: The maximum link traversal distance from the root URL during automated discovery.",
                "Run ID: A unique UUID identifying an individual pipeline execution run and its immutable audit logs.",
                "Benchmark Cluster: A peer group of projects configured for side-by-side comparative analysis; deleting a cluster never deletes member projects.",
            ],
            "what_happens_next": "These terms and standardized criteria govern all automated evaluation stages, score cards, and remediation recommendations across GEOlyse.",
            "important_notes": [
                "The 6 canonical criteria apply consistently across both HTML web pages and uploaded or discovered PDF documents.",
                "Run IDs should always be provided when diagnosing pipeline issues or reviewing historical audits.",
                "Deleting a benchmark cluster only dissolves the comparison grouping; underlying project data remains intact.",
            ],
        },
        "de": {
            "title": "GEOlyse-Glossar der Schlüsselbegriffe",
            "intents": [
                "begriffe und definitionen in geolyse",
                "definitionen der bewertungskriterien und metriken",
                "glossar der fachbegriffe in geolyse",
                "was bedeutet generative engine optimization",
            ],
            "keywords": ["glossar", "definitionen", "kriterien", "crawltiefe", "run id", "benchmark cluster", "geo score"],
            "suggested_prompts": [
                "Was sind die 6 kanonischen Bewertungskriterien?",
                "Wie sind Crawltiefe und Run-ID definiert?",
            ],
            "short_answer": "Dieses kanonische Glossar erläutert die zentralen Fachbegriffe, Bewertungskriterien und Systemkonzepte der GEOlyse-Plattform.",
            "steps": [
                "Generative Engine Optimization (GEO): Die methodische Optimierung von Inhalten, damit generative KI-Systeme diese zuverlässig erfassen, verarbeiten und als Quelle zitieren.",
                "Die 6 kanonischen Kriterien: Coverage (thematische Abdeckung), Evidence (belegbare Fakten und Daten), Coherence (logischer Aufbau), Clarity (Verständlichkeit und Gliederung), Authority (institutionelle Kompetenz) und Citation (strukturierte Zitationssignale).",
                "Crawltiefe: Die maximale Anzahl an Link-Ebenen, die der Crawler ausgehend von der Basis-URL erfasst.",
                "Run-ID: Eine eindeutige UUID, die einen einzelnen Pipeline-Analyselauf und dessen Protokolle kennzeichnet.",
                "Benchmark-Cluster: Eine Gruppe von Projekten für vergleichende Wettbewerbsanalysen; das Löschen eines Clusters löscht niemals die enthaltenen Projekte.",
            ],
            "what_happens_next": "Die definierten Kriterien bilden das mathematische Fundament für alle automatisierten KI-Prüfungen, Score-Karten und Aufgabenempfehlungen.",
            "important_notes": [
                "Die 6 Kriterien gelten einheitlich sowohl für HTML-Webseiten als auch für analysierte PDF-Dokumente.",
                "Geben Sie bei Supportanfragen oder Log-Prüfungen stets die betreffende Run-ID an.",
                "Das Entfernen eines Benchmark-Clusters löscht ausschließlich die Gruppierung, niemals die Projektdaten selbst.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 7. geo-and-generative-engine-optimization
    # -------------------------------------------------------------------------
    {
        "id": "geo-and-generative-engine-optimization",
        "category": "general",
        "contexts": ["global"],
        "actions": ["open_dashboard", "open_projects"],
        "related_articles": ["glossary", "product-overview", "data-and-analysis-lifecycle"],
        "en": {
            "title": "Understanding Generative Engine Optimization (GEO)",
            "intents": [
                "what is generative engine optimization",
                "difference between seo and geo",
                "how ai search engines cite websites",
                "optimizing content for generative engines",
            ],
            "keywords": ["geo", "generative engine optimization", "ai search", "citations", "perplexity", "chatgpt", "synthesizers"],
            "suggested_prompts": [
                "What makes GEO different from traditional SEO?",
                "How do generative AI engines decide which sources to cite?",
            ],
            "short_answer": "Generative Engine Optimization (GEO) is the discipline of structuring content so that generative AI answer engines cite your domain as an authoritative source in synthesized answers.",
            "steps": [
                "Understand that AI search engines (like Perplexity, ChatGPT Search, and Gemini) synthesize multi-source answers rather than displaying traditional blue link lists.",
                "Identify the retrieval mechanism: engines retrieve relevant text fragments, assess factual grounding, and cite sources that exhibit high evidence and authority.",
                "Audit pages against the 6 canonical criteria to locate structural deficiencies in content coverage, verifiable data, and source citation.",
                "Implement clear numerical claims, cited research publications, structured headings, and authoritative author attribution on target pages.",
                "Re-analyze your project in GEOlyse to verify that updated citation signals and clarity metrics have improved your overall GEO Score.",
            ],
            "what_happens_next": "Improved GEO signals increase the likelihood that large language models ingest and attribute your website during live web grounding and retrieval-augmented synthesis.",
            "important_notes": [
                "While SEO focuses on keyword density and backlinks, GEO prioritizes factual grounding, logical coherence, and explicit verifiability.",
                "Complex institutional documents and academic research PDFs play a critical role in establishing domain authority for AI answer engines.",
                "GEOlyse simulates modern generative search evaluation to deliver actionable guidance without relying on opaque search engine heuristics.",
            ],
        },
        "de": {
            "title": "Generative Engine Optimization (GEO) verstehen",
            "intents": [
                "was ist generative engine optimization",
                "unterschied zwischen seo und geo",
                "wie ki suchmaschinen websites zitieren",
                "inhalte fuer generative ki suchsysteme optimieren",
            ],
            "keywords": ["geo", "generative engine optimization", "ki suche", "zitate", "perplexity", "chatgpt", "synthese"],
            "suggested_prompts": [
                "Was unterscheidet GEO von traditioneller SEO?",
                "Wie entscheiden generative KI-Modelle welche Quellen zitiert werden?",
            ],
            "short_answer": "Generative Engine Optimization (GEO) ist die gezielte Aufbereitung von Inhalten, damit generative KI-Suchsysteme Ihre Webpräsenz als verlässliche Quelle in ihren Antworten zitieren.",
            "steps": [
                "Verstehen Sie das Prinzip: KI-Antwortmaschinen (wie Perplexity, ChatGPT Search und Gemini) fassen Informationen direkt zusammen, statt reine Linklisten anzuzeigen.",
                "Erkennen Sie die Zitationslogik: Sprachmodelle extrahieren relevante Abschnitte und zitieren bevorzugt Quellen mit hoher Faktenbelegbarkeit und fachlicher Autorität.",
                "Analysieren Sie Webseiten anhand der 6 kanonischen Kriterien, um Schwachstellen bei Datenbelegen, Struktur und Zitationssignalen aufzudecken.",
                "Ergänzen Sie konkrete Kennzahlen, wissenschaftliche Nachweise, hierarchische Zwischenüberschriften und transparente Urheberschaftsangaben.",
                "Führen Sie einen Folge-Analyselauf in GEOlyse durch, um den Anstieg Ihres GEO-Scores und der Zitationsbereitschaft zu überprüfen.",
            ],
            "what_happens_next": "Durch optimierte GEO-Signale steigt die Wahrscheinlichkeit signifikant, dass generative KI-Modelle Ihre Seiten bei Retrieval-Prozessen als primäre Quelle zitieren.",
            "important_notes": [
                "Im Gegensatz zu herkömmlicher SEO mit Fokus auf Keywords und Backlinks stehen bei GEO Faktenbelege, semantische Kohärenz und Nachprüfbarkeit im Mittelpunkt.",
                "Institutionelle PDF-Dokumente und Forschungsberichte stellen für KI-Modelle besonders wertvolle Autoritätssignale dar.",
                "GEOlyse simuliert die Zitationsmechanismen führender Antwortmaschinen objektiv und nachvollziehbar.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 8. data-and-analysis-lifecycle
    # -------------------------------------------------------------------------
    {
        "id": "data-and-analysis-lifecycle",
        "category": "general",
        "contexts": ["global"],
        "actions": ["open_dashboard", "open_projects"],
        "related_articles": ["product-overview", "privacy-and-data-retention", "geo-and-generative-engine-optimization"],
        "en": {
            "title": "End-to-End Data and Analysis Lifecycle",
            "intents": [
                "how does data flow through the analysis pipeline",
                "what happens during an audit run",
                "stages from crawl to final report",
                "data lifecycle in geolyse",
            ],
            "keywords": ["lifecycle", "pipeline stages", "crawling", "extraction", "ocr", "evaluation", "synthesis"],
            "suggested_prompts": [
                "What stages does a project analysis run go through?",
                "How is raw crawled data transformed into GEO scores?",
            ],
            "short_answer": "Every project audit executes through an automated, five-stage asynchronous pipeline orchestrated by Prefect, transforming raw URLs into structured GEO scores and recommendations.",
            "steps": [
                "Stage 1 (Discovery): The crawler traverses your website within configured crawl depth and path filters, discovering HTML links and linked PDF documents.",
                "Stage 2 (Content Extraction): Target web pages are fetched, HTML boilerplate is stripped, and sanitized textual content is extracted.",
                "Stage 3 (PDF Processing): Discovered PDF files are downloaded and processed; scanned documents automatically pass through OCR to extract readable text.",
                "Stage 4 (LLM Evaluation): Extracted page and document texts are independently assessed against the 6 canonical criteria by evaluation models.",
                "Stage 5 (Synthesis): Stage findings roll up into domain-level GEO scores, radar distributions, content gap summaries, and prioritized tasks.",
            ],
            "what_happens_next": "Once synthesis finishes, the run status transitions to Completed, project overview cards refresh, and formal PDF report generation becomes available.",
            "important_notes": [
                "Only one active analysis run can execute per project at any given time to avoid state collisions.",
                "Pipeline executions are idempotent and can be safely retried or cancelled without corrupting historical audit records.",
                "Intermediate crawl snapshots and evaluation logs are cataloged under the run's unique Run ID for thorough auditing.",
            ],
        },
        "de": {
            "title": "Der ganzheitliche Daten- und Analyse-Lebenszyklus",
            "intents": [
                "wie laeuft die analyse pipeline ab",
                "phasen eines audit laufs von crawl bis bericht",
                "datenfluss und phasen der analyse",
                "lebenszyklus der auditergebnisse",
            ],
            "keywords": ["lebenszyklus", "pipeline phasen", "crawling", "extraktion", "ocr", "evaluierung", "synthese"],
            "suggested_prompts": [
                "Welche Phasen durchlaeuft ein Projekt-Audit?",
                "Wie werden gecrawlte Rohdaten in GEO-Scores umgewandelt?",
            ],
            "short_answer": "Jedes Projekt-Audit durchläuft eine automatisierte, fünfstufige Pipeline unter Prefect-Orchestrierung, die Rohdaten in aussagekräftige GEO-Scores und Aufgaben überführt.",
            "steps": [
                "Phase 1 (Discovery): Der Crawler durchsucht die Zielwebsite innerhalb der konfigurierten Crawltiefe nach internen HTML-Links und PDF-Dateien.",
                "Phase 2 (Inhaltsextraktion): Webseiten werden heruntergeladen, von Seitenelementen wie Navigation bereinigt und in standardisierten Text umgewandelt.",
                "Phase 3 (PDF-Verarbeitung): Verlinkte PDFs werden geladen; eingescannte Dokumente durchlaufen eine optische Zeichenerkennung (OCR).",
                "Phase 4 (KI-Evaluierung): Extrahierte Texte werden von KI-Modellen anhand der 6 kanonischen Kriterien bewertet und Zitate extrahiert.",
                "Phase 5 (Synthese): Alle Einzelwertungen fließen in den Gesamt-GEO-Score, Kriterienradare, Themenlücken und priorisierte Handlungsempfehlungen ein.",
            ],
            "what_happens_next": "Nach Abschluss der Synthese wechselt der Status auf Abgeschlossen, die Projektansicht aktualisiert sich und formelle PDF-Prüfberichte können erzeugt werden.",
            "important_notes": [
                "Pro Projekt kann immer nur ein einziger Analyselauf gleichzeitig aktiv sein, um Datenkonflikte auszuschließen.",
                "Pipeline-Läufe sind idempotent aufgebaut und können bei Fehlern sicher neu gestartet oder abgebrochen werden.",
                "Alle Zwischenergebnisse und Auswertungen bleiben unter der eindeutigen Run-ID dauerhaft archiviert und nachvollziehbar.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 9. privacy-and-data-retention
    # -------------------------------------------------------------------------
    {
        "id": "privacy-and-data-retention",
        "category": "general",
        "contexts": ["global", "account"],
        "actions": ["open_account"],
        "related_articles": ["account-security", "data-and-analysis-lifecycle", "admin-access"],
        "en": {
            "title": "Privacy, Security, and Data Retention Policies",
            "intents": [
                "how geolyse handles data retention and privacy",
                "what data is stored during website audits",
                "retention period for crawl and chat logs",
                "gdpr and institutional data security compliance",
            ],
            "keywords": ["privacy", "data retention", "compliance", "gdpr", "cleanup", "security", "encryption"],
            "suggested_prompts": [
                "What website audit data does GEOlyse retain?",
                "How long are Copilot conversations and raw crawl snapshots stored?",
            ],
            "short_answer": "GEOlyse adheres to strict European data privacy standards (GDPR) and secure retention practices, storing only publicly accessible website content and necessary audit metadata.",
            "steps": [
                "Review data classification: GEOlyse solely collects publicly accessible website text, public PDF documents, and system performance metrics.",
                "Understand conversation retention: Copilot chat sessions are stored securely in local database tables and can be cleared at any time.",
                "Scheduled retention flows automatically prune obsolete raw crawl artifacts, OCR temporary files, and expired session tokens.",
                "Audit logs maintain permanent records of analysis executions, score progression, and formal report deliverables.",
                "In the event of project deletion, all associated pages, PDF records, scores, recommendations, and conversation threads are permanently cascaded.",
            ],
            "what_happens_next": "Automated maintenance flows ensure that temporary cache entries and staging buffers are systematically purged according to retention limits.",
            "important_notes": [
                "GEOlyse does not ingest personal user credentials, private intranets, or paywalled sensitive data.",
                "All communication between client, backend API, and database services utilizes TLS encryption.",
                "The platform operates under a single-admin architectural boundary, eliminating cross-tenant data leakage risks.",
            ],
        },
        "de": {
            "title": "Datenschutz, Sicherheit und Aufbewahrungsfristen",
            "intents": [
                "wie geolyse datenschutz und aufbewahrung handhabt",
                "welche daten bei website audits gespeichert werden",
                "aufbewahrungsfristen fuer crawl daten und chats",
                "dsgvo und datensicherheit fuer institutionen",
            ],
            "keywords": ["datenschutz", "aufbewahrungsfristen", "compliance", "dsgvo", "bereinigung", "sicherheit", "verschluesselung"],
            "suggested_prompts": [
                "Welche Daten speichert GEOlyse bei Website-Audits?",
                "Wie lange bleiben Copilot-Gespraeche und Rohdaten gespeichert?",
            ],
            "short_answer": "GEOlyse erfüllt ausnahmslos strenge europäische Datenschutzstandards (DSGVO) und speichert für Analysen ausschließlich frei zugängliche Webinhalte sowie betriebsnotwendige Audit-Metadaten.",
            "steps": [
                "Datenklassifizierung prüfen: GEOlyse erfasst bei Crawls ausschließlich frei über das Web erreichbare HTML-Texte, öffentliche PDF-Dateien und technische Metadaten.",
                "Dialogspeicherung nachvollziehen: Alle mit dem Copilot geführten Unterhaltungen verbleiben in der gesicherten lokalen Datenbank und können jederzeit manuell gelöscht werden.",
                "Aufbewahrungsfristen verstehen: Automatisierte Bereinigungsflows entfernen temporäre Crawl-Artefakte, OCR-Zwischenspeicher und abgelaufene Sitzungstoken in regelmäßigen Intervallen.",
                "Revisionssichere Protokollierung nutzen: Audit-Historien protokollieren abgeschlossene Analyseläufe, historische GEO-Scores und erstellte PDF-Berichte zuverlässig.",
                "Vollständige Datenlöschung veranlassen: Beim endgültigen Löschen eines Projekts werden sämtliche zugehörigen Seitenbefunde, PDF-Analysen, Aufgaben und Chat-Verläufe unwiderruflich entfernt.",
            ],
            "what_happens_next": "Automatisierte Systemroutinen und Hintergrund-Aufgaben sorgen kontinuierlich dafür, dass temporäre Cache-Dateien, Log-Einträge und Berechnungsdaten nach Ablauf der definierten Aufbewahrungsfristen verlässlich gelöscht werden.",
            "important_notes": [
                "GEOlyse erfasst zu keinem Zeitpunkt persönliche Zugangsdaten Dritter, passwortgeschützte Intranetinhalte oder vertrauliche interne Dokumente.",
                "Sämtliche Kommunikationskanäle zwischen Benutzeroberfläche, API-Endpunkten und Datenbankdiensten sind durch moderne TLS-Verschlüsselung geschützt.",
                "Durch das konsequente Single-Admin-Modell sind Risiken einer versehentlichen Datenweitergabe zwischen verschiedenen Mandanten architektonisch vollständig ausgeschlossen.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 10. supported-languages
    # -------------------------------------------------------------------------
    {
        "id": "supported-languages",
        "category": "general",
        "contexts": ["global"],
        "actions": ["open_dashboard"],
        "related_articles": ["platform-navigation", "welcome", "product-overview"],
        "en": {
            "title": "Supported Languages and Localization",
            "intents": [
                "what languages does geolyse support",
                "how to switch language between english and german",
                "multilingual website content analysis",
                "language capabilities in copilot and reports",
            ],
            "keywords": ["languages", "localization", "german", "english", "locale switch", "multilingual", "translation"],
            "suggested_prompts": [
                "Can GEOlyse analyze websites written in German or English?",
                "How do I switch the platform language between English and German?",
            ],
            "short_answer": "GEOlyse offers comprehensive native bilingual support in English and German across its user interface, audit evaluation pipeline, Copilot assistant, and formal reports.",
            "steps": [
                "Click the language selector in the navigation header to switch the interface between English (en) and German (de).",
                "The platform instantly updates all UI text, navigation menus, and documentation while preserving your active view.",
                "Configure website audits for German, English, or multilingual web domains without needing manual language flags.",
                "Interact with the Copilot drawer in either English or German; responses and citations automatically match your query language.",
                "Select your target language when generating formal publication-ready PDF reports from the Reports tab.",
            ],
            "what_happens_next": "Your chosen locale preference is preserved in browser storage, ensuring consistent navigation and localized documentation across subsequent visits.",
            "important_notes": [
                "The LLM evaluation pipeline naturally evaluates German and English textual semantics against the 6 canonical criteria.",
                "Formal audit reports can be rendered in either language regardless of the website's original primary language.",
                "URLs and internal route identifiers maintain consistent path structures across both supported languages.",
            ],
        },
        "de": {
            "title": "Unterstützte Sprachen und Lokalisierung",
            "intents": [
                "welche sprachen unterstuetzt geolyse",
                "sprache zwischen deutsch und englisch wechseln",
                "analyse mehrsprachiger websites",
                "sprachunterstuetzung in copilot und berichten",
            ],
            "keywords": ["sprachen", "lokalisierung", "deutsch", "englisch", "sprachwechsel", "mehrsprachigkeit", "uebersetzung"],
            "suggested_prompts": [
                "Kann GEOlyse deutsche und englische Websites analysieren?",
                "Wie wechsle ich die Sprache der Oberflaeche zwischen Deutsch und Englisch?",
            ],
            "short_answer": "GEOlyse bietet eine umfassende native Unterstützung für Deutsch und Englisch in der gesamten Benutzeroberfläche, der KI-Evaluierungspipeline, im Copilot-Assistenten sowie in formellen Prüfberichten.",
            "steps": [
                "Klicken Sie auf den Sprachwechsler in der oberen Navigationsleiste, um die Benutzeroberfläche nahtlos zwischen Deutsch (de) und Englisch (en) umzuschalten.",
                "Die Plattform aktualisiert unmittelbar alle Menüpunkte, Formulare, Statusanzeigen und Hilfetexte, während Ihre aktuelle Arbeitsansicht vollständig erhalten bleibt.",
                "Erfassen und analysieren Sie deutsche, englische oder gemischtsprachige Webauftritte ohne manuelle Voreinstellung oder getrennte Sprachkonfigurationen.",
                "Nutzen Sie den integrierten Copilot flexibel auf Deutsch oder Englisch; Antworten, Hilfetexte und Quellenbelege werden automatisch in der gewählten Anfragesprache formuliert.",
                "Wählen Sie Ihre gewünschte Zielsprache beim Exportieren publikationsreifer PDF-Prüfberichte im Modul Berichte aus.",
            ],
            "what_happens_next": "Ihre gewählte Spracheinstellung wird dauerhaft im lokalen Browserspeicher hinterlegt, sodass künftige Sitzungen, Benachrichtigungen und Hilfeseiten automatisch in der bevorzugten Sprache erscheinen.",
            "important_notes": [
                "Die mehrstufige Evaluierungspipeline bewertet deutsche und englische Fachtexte gleichermaßen semantisch präzise anhand der 6 kanonischen Kriterien.",
                "Formelle Audit-Berichte können unabhängig von der Originalsprache der untersuchten Webseiten wahlweise auf Deutsch oder Englisch generiert werden.",
                "Interne Routen und System-Aktions-IDs bleiben über beide Sprachversionen hinweg identisch strukturiert.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 11. signing-in
    # -------------------------------------------------------------------------
    {
        "id": "signing-in",
        "category": "account",
        "contexts": ["global", "account"],
        "actions": ["open_dashboard", "open_account"],
        "related_articles": ["session-expired", "account-security", "change-password"],
        "en": {
            "title": "Signing In to GEOlyse",
            "intents": [
                "how to log into geolyse",
                "signing in as administrator",
                "troubleshooting login issues",
                "entering credentials for geolyse portal",
            ],
            "keywords": ["sign in", "login", "credentials", "password", "administrator", "authentication"],
            "suggested_prompts": [
                "How do I sign in to the administrator portal?",
                "What should I do if my login credentials are rejected?",
            ],
            "short_answer": "Administrators authenticate to GEOlyse using their designated administrative username and secure password on the dedicated portal sign-in interface.",
            "steps": [
                "Navigate to the sign-in screen if you do not have an active authenticated browser session.",
                "Enter your registered administrative username or email address into the username input field.",
                "Enter your confidential administrator password into the protected password entry field.",
                "Click Sign in to dispatch your authentication credentials to the backend verification service.",
                "Upon successful credential verification, you will be redirected automatically to the Global Dashboard.",
            ],
            "what_happens_next": "A cryptographically signed, secure session cookie is set in your browser, granting full administrative privileges to audit projects, pipeline triggers, and platform settings.",
            "important_notes": [
                "GEOlyse employs a dedicated single-admin architecture with no public user self-registration or multi-tenant team invites.",
                "Repeated unsuccessful sign-in attempts will trigger automated rate limiting to defend against brute-force attacks.",
                "If your credentials are not accepted, verify keyboard caps-lock state or contact the system administrator hosting the instance.",
            ],
        },
        "de": {
            "title": "Bei GEOlyse anmelden",
            "intents": [
                "bei geolyse anmelden",
                "als administrator einloggen",
                "probleme beim login beheben",
                "anmeldedaten im portal eingeben",
            ],
            "keywords": ["anmelden", "login", "zugangsdaten", "passwort", "administrator", "authentifizierung"],
            "suggested_prompts": [
                "Wie melde ich mich im Administrationsbereich an?",
                "Was tue ich wenn meine Anmeldedaten abgelehnt werden?",
            ],
            "short_answer": "Administratoren melden sich mit ihrem festgelegten Benutzernamen und dem zugehörigen sicheren Kennwort über die dedizierte Anmeldemaske bei GEOlyse an.",
            "steps": [
                "Rufen Sie die Anmeldeseite auf, falls Sie über keine aktive authentifizierte Sitzung in Ihrem Browser verfügen.",
                "Geben Sie Ihren registrierten administrativen Benutzernamen oder Ihre hinterlegte E-Mail-Adresse in das Eingabefeld ein.",
                "Tragen Sie Ihr vertrauliches Administrator-Kennwort in das geschützte Passwortfeld ein.",
                "Klicken Sie auf Anmelden, um Ihre Zugangsdaten an den internen Authentifizierungsdienst zu übermitteln.",
                "Nach erfolgreicher Validierung der Zugangsdaten werden Sie unmittelbar auf das globale Dashboard weitergeleitet.",
            ],
            "what_happens_next": "Das System setzt ein kryptografisch geschütztes Sitzungscookie im Browser, das den vollständigen Zugriff auf Projektverwaltung, Pipeline-Starts und administrative Konfigurationen autorisiert.",
            "important_notes": [
                "GEOlyse basiert auf einem geschlossenen Single-Admin-Modell ohne öffentliche Selbstregistrierung oder mehrstufige Team-Einladungen.",
                "Wiederholte fehlerhafte Anmeldeversuche aktivieren eine temporäre Ratendrosselung zum wirksamen Schutz vor Brute-Force-Angriffen.",
                "Sollte die Anmeldung fehlschlagen, überprüfen Sie die Feststelltaste Ihrer Tastatur oder kontaktieren Sie die Administration des Host-Servers.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 12. session-expired
    # -------------------------------------------------------------------------
    {
        "id": "session-expired",
        "category": "account",
        "contexts": ["global", "account"],
        "actions": ["open_dashboard"],
        "related_articles": ["signing-in", "logout-and-session-revocation", "account-security"],
        "en": {
            "title": "Handling Session Expiration and Reauthentication",
            "intents": [
                "what to do when session expires",
                "session timeout error during use",
                "re-authenticate after inactivity",
                "automatic token refresh and sign in prompt",
            ],
            "keywords": ["session expired", "timeout", "re-authenticate", "token", "inactivity", "security token"],
            "suggested_prompts": [
                "Why did my GEOlyse session expire?",
                "How do I restore my active session without losing unsaved changes?",
            ],
            "short_answer": "Administrative sessions automatically expire after a prolonged period of inactivity to prevent unauthorized access and protect sensitive audit data.",
            "steps": [
                "Observe the session expiration warning modal or notification indicating that your active authorization token has lapsed.",
                "Enter your current administrative password into the re-authentication prompt displayed on screen.",
                "Click Confirm or Sign in to renew your secure session token with the authentication backend.",
                "If automatically redirected to the primary sign-in screen, enter your complete administrative credentials.",
                "Following successful re-authentication, the application will return you directly to your previous working screen.",
            ],
            "what_happens_next": "A fresh session token is generated, renewing your administrative authority and resuming real-time dashboard subscriptions and background task monitoring.",
            "important_notes": [
                "Active background pipeline runs and scheduled crawls continue processing on the server without interruption during session timeouts.",
                "Inactivity timeouts protect privileged administrator controls if a workstation is temporarily left unattended.",
                "Verify that browser cookies and local storage are enabled to ensure seamless re-authentication cycles.",
            ],
        },
        "de": {
            "title": "Umgang mit abgelaufenen Sitzungen und Re-Authentifizierung",
            "intents": [
                "was tun wenn die sitzung ablaeuft",
                "sitzungszeitueberschreitung waehrend der nutzung",
                "reauthentifizierung nach inaktivitaet",
                "token aktualisierung und anmeldeaufforderung",
            ],
            "keywords": ["sitzung abgelaufen", "timeout", "reauthentifizierung", "token", "inaktivitaet", "sicherheitsabfrage"],
            "suggested_prompts": [
                "Warum ist meine GEOlyse-Sitzung abgelaufen?",
                "Wie melde ich mich nach einem Timeout wieder sicher an?",
            ],
            "short_answer": "Administratorsitzungen laufen nach einer festgelegten Inaktivitätszeit automatisch ab, um privilegierte Verwaltungsfunktionen und Prüfdaten vor unbefugtem Zugriff zu schützen.",
            "steps": [
                "Achten Sie auf den modalen Hinweis oder das Banner zur abgelaufenen Sitzung, das über den Ablauf des Authentifizierungs-Tokens informiert.",
                "Geben Sie Ihr aktuelles Administrator-Kennwort in die angezeigte Re-Authentifizierungsmaske ein.",
                "Klicken Sie auf Bestätigen oder Anmelden, um Ihr sicheres Sitzungstoken beim Authentifizierungsdienst zu erneuern.",
                "Falls Sie zur Hauptanmeldeseite weitergeleitet werden, geben Sie Ihre regulären Zugangsdaten vollständig ein.",
                "Nach erfolgreicher erneuter Anmeldung führt die Plattform Sie automatisch zu Ihrer vorherigen Arbeitsansicht zurück.",
            ],
            "what_happens_next": "Es wird ein neues Autorisierungstoken ausgestellt, das Ihre administrativen Rechte wiederherstellt und Live-Statusaktualisierungen im Dashboard reaktiviert.",
            "important_notes": [
                "Bereits gestartete Pipeline-Analyseläufe und Crawling-Prozesse laufen auf dem Server unabhängig von Ihrer Browsersitzung fehlerfrei weiter.",
                "Automatische Timeouts schützen sensible administrative Systemeinstellungen, falls ein Arbeitsplatz ungesperrt bleibt.",
                "Stellen Sie sicher, dass Cookies und lokaler Speicher im Browser zugelassen sind, um Re-Authentifizierungen zuverlässig zu ermöglichen.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 13. account-profile
    # -------------------------------------------------------------------------
    {
        "id": "account-profile",
        "category": "account",
        "contexts": ["global", "account"],
        "actions": ["open_account"],
        "related_articles": ["change-password", "admin-access", "account-security"],
        "en": {
            "title": "Managing Administrator Profile and Contact Details",
            "intents": [
                "view and update administrator profile",
                "change admin contact email address",
                "manage account profile settings",
                "where to find administrator profile info",
            ],
            "keywords": ["profile", "admin profile", "contact email", "username", "account settings", "administrator"],
            "suggested_prompts": [
                "Where can I view my administrator profile settings?",
                "How do I update my primary notification email?",
            ],
            "short_answer": "The Account Profile view provides management tools for reviewing administrator credentials, display information, and primary notification contact details.",
            "steps": [
                "Open the Account section by clicking the user avatar or Account item in the primary navigation sidebar.",
                "Locate the Profile Details card displaying your assigned username and registered administrative email.",
                "Update your contact email address or system display name within the corresponding input fields.",
                "Click Save changes to persist your updated profile configuration to the application database.",
                "Review the green confirmation notification indicating that your profile updates have been successfully applied.",
            ],
            "what_happens_next": "Updated profile information takes effect immediately across platform audit records, administrative email alerts, and generated formal report metadata.",
            "important_notes": [
                "Under GEOlyse's single-admin model, the profile represents the sole administrative user responsible for the entire system.",
                "Updating your notification email modifies system communication targets without altering your primary login username or secret.",
                "Copilot is restricted by system security policies from viewing or altering administrator profile credentials.",
            ],
        },
        "de": {
            "title": "Administratorprofil und Kontaktdaten verwalten",
            "intents": [
                "administratorprofil einsehen und aktualisieren",
                "kontakt e-mail-adresse des admins aendern",
                "profileinstellungen verwalten",
                "wo finde ich profilinformationen des administrators",
            ],
            "keywords": ["profil", "admin profil", "kontakt email", "benutzername", "kontoeinstellungen", "administrator"],
            "suggested_prompts": [
                "Wo kann ich meine Profileinstellungen einsehen?",
                "Wie aktualisiere ich meine hinterlegte E-Mail-Adresse?",
            ],
            "short_answer": "Der Bereich Kontoprofil ermöglicht Administratoren die Einsicht und Pflege ihrer Identitätsdaten, des Benutzernamens sowie der primären Benachrichtigungsadresse.",
            "steps": [
                "Öffnen Sie den Bereich Konto über das Benutzersymbol oder den Menüpunkt in der primären Seitenleiste.",
                "Finden Sie den Abschnitt Profildetails mit der Übersicht über den aktiven Benutzernamen und die hinterlegte E-Mail-Adresse.",
                "Passen Sie Ihre Kontakt-E-Mail-Adresse oder den angezeigten Namen in den entsprechenden Textfeldern an.",
                "Klicken Sie auf Änderungen speichern, um die aktualisierten Daten dauerhaft in der Systemdatenbank zu sichern.",
                "Prüfen Sie die Bestätigungsmeldung, die den erfolgreichen Abschluss der Profilaktualisierung anzeigt.",
            ],
            "what_happens_next": "Die aktualisierten Angaben werden unmittelbar für alle Systembenachrichtigungen, Audit-Protokolle und als Urheberangaben in formalen Prüfberichten wirksam.",
            "important_notes": [
                "Im Single-Admin-Modell von GEOlyse repräsentiert dieses Profil den alleinigen Systemadministrator der gesamten Plattform.",
                "Die Änderung der Kontaktadresse betrifft Benachrichtigungen, ändert jedoch weder Ihren Benutzernamen noch das bestehende Kennwort.",
                "Der Copilot darf und kann aus Sicherheitsgründen keinerlei Profildaten oder administrative Zugangsdaten einsehen oder modifizieren.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 14. change-password
    # -------------------------------------------------------------------------
    {
        "id": "change-password",
        "category": "account",
        "contexts": ["global", "account"],
        "actions": ["open_account"],
        "related_articles": ["account-security", "signing-in", "account-profile"],
        "en": {
            "title": "Changing Your Administrator Password",
            "intents": [
                "how to change administrator password",
                "update account password safely",
                "password complexity requirements in geolyse",
                "reset or change login credentials",
            ],
            "keywords": ["change password", "update password", "credentials", "security", "password policy", "account"],
            "suggested_prompts": [
                "How do I change my administrator password?",
                "What are the password security requirements?",
            ],
            "short_answer": "Administrators can securely update their access credentials within Account settings by validating their current password and providing a new compliant secret.",
            "steps": [
                "Navigate to Account from the main navigation sidebar and select the Security tab.",
                "Locate the Change Password form and enter your existing credentials into the Current Password field.",
                "Type your proposed new password into the New Password field, meeting all complexity criteria.",
                "Re-type the exact new password into the Confirm New Password verification field.",
                "Click Update password to submit and cryptographically hash the updated secret in the database.",
            ],
            "what_happens_next": "The security layer hashes your new secret with modern cryptographic standards, invalidating previous session tokens and requiring re-authentication.",
            "important_notes": [
                "Passwords must be at least 8 characters long and should contain a mix of uppercase letters, lowercase letters, numbers, and symbols.",
                "Copilot is strictly prevented from inspecting, modifying, or resetting administrator passwords under all circumstances.",
                "If the existing password is completely lost, a manual reset must be executed through server environment settings or database administration.",
            ],
        },
        "de": {
            "title": "Administrator-Passwort ändern",
            "intents": [
                "administrator passwort aendern",
                "kontopasswort sicher aktualisieren",
                "passwortanforderungen in geolyse",
                "zugangsdaten zuruecksetzen oder aendern",
            ],
            "keywords": ["passwort aendern", "passwort aktualisieren", "zugangsdaten", "sicherheit", "passwortrichtlinie", "konto"],
            "suggested_prompts": [
                "Wie aendere ich mein Administrator-Passwort?",
                "Welche Sicherheitsanforderungen gelten fuer das Passwort?",
            ],
            "short_answer": "Administratoren können ihr Zugangskennwort im Kontobereich sicher aktualisieren, indem sie das aktuelle Kennwort bestätigen und ein neues starkes Passwort festlegen.",
            "steps": [
                "Wechseln Sie über die Hauptseitenleiste in den Bereich Konto und wählen Sie den Reiter Sicherheit.",
                "Geben Sie im Formular zur Passwortänderung Ihr bisheriges Kennwort in das Feld Aktuelles Passwort ein.",
                "Tragen Sie Ihr gewünschtes neues Passwort unter Beachtung der Richtlinien in das Feld Neues Passwort ein.",
                "Wiederholen Sie das neue Kennwort exakt im Bestätigungsfeld Neues Passwort bestätigen.",
                "Klicken Sie auf Passwort aktualisieren, um das Kennwort kryptografisch gesichert in der Datenbank zu hinterlegen.",
            ],
            "what_happens_next": "Das neue Passwort wird nach modernen Hashing-Standards gespeichert, bestehende Sitzungen werden invalidiert und künftige Anmeldungen verlangen das neue Kennwort.",
            "important_notes": [
                "Ein sicheres Kennwort muss mindestens 8 Zeichen umfassen und sollte Großbuchstaben, Kleinbuchstaben, Ziffern und Sonderzeichen kombinieren.",
                "Der Copilot ist aus Sicherheitsgründen strikt davon ausgeschlossen, Passwörter abzufragen, zu generieren oder zu verändern.",
                "Bei vollständigem Verlust des aktiven Kennworts ist ein manueller Reset über Server-Umgebungsvariablen oder die Datenbank nötig.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 15. account-security
    # -------------------------------------------------------------------------
    {
        "id": "account-security",
        "category": "account",
        "contexts": ["global", "account"],
        "actions": ["open_account"],
        "related_articles": ["change-password", "logout-and-session-revocation", "admin-access"],
        "en": {
            "title": "Administrator Account Security and Session Isolation",
            "intents": [
                "how geolyse protects administrator credentials",
                "best practices for account security",
                "session isolation and secure cookie handling",
                "preventing unauthorized platform access",
            ],
            "keywords": ["security", "session isolation", "http-only cookies", "credential safety", "hardening", "protection"],
            "suggested_prompts": [
                "How does GEOlyse ensure administrator account security?",
                "What session management safeguards are in place?",
            ],
            "short_answer": "GEOlyse enforces comprehensive administrative account security through cryptographic password hashing, strict session isolation, and hardened browser storage policies.",
            "steps": [
                "Examine cookie attributes: Authentication tokens are stored exclusively in HttpOnly, SameSite=Lax, and Secure cookies to block client-side script inspection.",
                "Verify network transport: Confirm that all access to the web dashboard and REST API occurs over encrypted TLS (HTTPS) connections.",
                "Maintain credential hygiene: Rotate administrator passwords regularly and ensure they are not reused across external services.",
                "Terminate sessions on shared hardware: Use the explicit Sign out option whenever leaving non-dedicated or shared administrative computers.",
                "Protect server configurations: Keep backend environment variable files containing database connection secrets and AI provider keys strictly locked down.",
            ],
            "what_happens_next": "Automated security middleware monitors inbound requests, enforces token signatures, and terminates dormant sessions when inactivity limits are reached.",
            "important_notes": [
                "Copilot is sandboxed and completely barred from inspecting environment secrets, session cookies, or administrator account tables.",
                "The dedicated single-admin model inherently eliminates privilege escalation vulnerabilities, multi-tenant leaks, and unauthorized user invitations.",
                "Authentication events and security transitions are written to system logs to maintain institutional compliance and accountability.",
            ],
        },
        "de": {
            "title": "Kontosicherheit und Sitzungsisolierung",
            "intents": [
                "wie geolyse administratorzugangsdaten schuetzt",
                "best practices fuer kontosicherheit",
                "sitzungsisolierung und sichere cookie verwaltung",
                "unbefugten plattformzugriff verhindern",
            ],
            "keywords": ["sicherheit", "sitzungsisolierung", "httponly cookies", "zugangsschutz", "haertung", "datensicherheit"],
            "suggested_prompts": [
                "Wie schuetzt GEOlyse das Administratorkonto?",
                "Welche Schutzmechanismen greifen bei der Sitzungsverwaltung?",
            ],
            "short_answer": "GEOlyse schützt das Administratorkonto durch kryptografisches Passwort-Hashing, strikte Sitzungsisolierung und gehärtete Cookie-Sicherheitsrichtlinien.",
            "steps": [
                "Cookie-Sicherheitsattribute prüfen: Sitzungstoken werden als HttpOnly, SameSite=Lax und Secure übertragen, wodurch clientseitige XSS-Angriffe abgewehrt werden.",
                "Verschlüsselten Transport sicherstellen: Gewährleisten Sie, dass der Zugriff auf Benutzeroberfläche und REST-APIs ausnahmslos über TLS (HTTPS) erfolgt.",
                "Passworthygienen einhalten: Aktualisieren Sie das administrative Kennwort regelmäßig und verwenden Sie keine Passwörter aus anderen Systemen.",
                "Sitzungen an fremden Geräten beenden: Nutzen Sie die explizite Abmeldefunktion konsequent beim Verlassen ungesicherter oder geteilter Rechner.",
                "Serverkonfigurationen absichern: Schützen Sie Server-Umgebungsdateien (.env) mit Datenbankzugangsdaten und KI-API-Schlüsseln vor unbefugtem Lesezugriff.",
            ],
            "what_happens_next": "Integrierte Sicherheits-Middleware prüft eingehende Tokensignaturen kontinuierlich und beendet inaktive Sitzungen nach Ablauf definierter Fristen automatisch.",
            "important_notes": [
                "Der Copilot arbeitet streng isoliert und kann weder Servergeheimnisse noch Sitzungstoken oder Benutzerpasswörter einsehen.",
                "Das fokussierte Single-Admin-Modell schließt Berechtigungseskalationen und Datenabflüsse zwischen Mandanten strukturell vollständig aus.",
                "Alle sicherheitsrelevanten Anmelde- und Sitzungsereignisse werden zur Einhaltung von Compliance-Vorgaben in Systemprotokollen erfasst.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 16. logout-and-session-revocation
    # -------------------------------------------------------------------------
    {
        "id": "logout-and-session-revocation",
        "category": "account",
        "contexts": ["global", "account"],
        "actions": ["open_account"],
        "related_articles": ["signing-in", "session-expired", "account-security"],
        "en": {
            "title": "Logging Out and Revoking Sessions",
            "intents": [
                "how to log out of geolyse safely",
                "revoking active authentication session",
                "clearing auth cookies and cached tokens",
                "terminating administrator access",
            ],
            "keywords": ["logout", "sign out", "session revocation", "clear cookies", "terminate session", "security"],
            "suggested_prompts": [
                "How do I safely sign out of GEOlyse?",
                "Does logging out invalidate all cached authentication cookies?",
            ],
            "short_answer": "Logging out of GEOlyse invalidates your active administrative session on the server and purges all authentication cookies and cached tokens from your browser.",
            "steps": [
                "Click on the administrator profile badge or the Account link in the primary navigation menu.",
                "Select the Sign out or Log out button in the account management view.",
                "Confirm the action if prompted by your browser or confirmation dialog.",
                "Wait while the client sends a session revocation request to the backend authentication service.",
                "Verify that you are automatically returned to the public administrative sign-in screen.",
            ],
            "what_happens_next": "The server marks the session token as revoked and the browser deletes the authentication cookie, blocking subsequent protected API requests until re-authentication.",
            "important_notes": [
                "Background pipeline runs, crawling jobs, and scheduled reports continue operating on the server without interruption after sign out.",
                "Always perform an explicit sign out when finishing administrative work on shared, public, or loaner hardware.",
                "Merely closing the browser window might not immediately revoke session cookies depending on local browser session restore settings.",
            ],
        },
        "de": {
            "title": "Abmelden und Sitzungswiderruf",
            "intents": [
                "sich sicher von geolyse abmelden",
                "aktive authentifizierungssitzung widerrufen",
                "auth cookies und token loeschen",
                "administratorzugriff sicher beenden",
            ],
            "keywords": ["abmelden", "logout", "sitzungswiderruf", "cookies loeschen", "sitzung beenden", "sicherheit"],
            "suggested_prompts": [
                "Wie melde ich mich sicher von GEOlyse ab?",
                "Werden beim Abmelden alle Authentifizierungs-Cookies widerrufen?",
            ],
            "short_answer": "Das Abmelden von GEOlyse widerruft die aktive Administratorsitzung auf dem Server und entfernt alle Authentifizierungs-Cookies und gecachten Tokens aus dem Browser.",
            "steps": [
                "Klicken Sie auf Ihr Administrator-Profilsymbol oder öffnen Sie den Menüpunkt Konto in der Hauptnavigation.",
                "Wählen Sie die Schaltfläche Abmelden im Kontoverwaltungsbereich aus.",
                "Bestätigen Sie den Vorgang, falls ein Bestätigungsdialog im Browserfenster eingeblendet wird.",
                "Das Frontend sendet eine strukturierte Widerrufsanfrage an den Authentifizierungsendpunkt des Servers.",
                "Überprüfen Sie die unmittelbare Weiterleitung auf die standardmäßige Anmeldeseite der Plattform.",
            ],
            "what_happens_next": "Der Server entwertet das aktive Token und der Browser löscht das Authentifizierungscookie, sodass jeder künftige Zugriff eine erneute Anmeldung erfordert.",
            "important_notes": [
                "Laufende Hintergrund-Pipelines, Web-Crawls und terminierte Berichterstellungen setzen ihre Arbeit auf dem Server unbeeinflusst fort.",
                "Führen Sie immer eine explizite Abmeldung durch, wenn Sie an geteilten, geliehenen oder öffentlich zugänglichen Computern arbeiten.",
                "Das bloße Schließen von Tabs beendet die Sitzung je nach Wiederherstellungsoptionen des Browsers unter Umständen nicht sofort.",
            ],
        },
    },
    # -------------------------------------------------------------------------
    # 17. admin-access
    # -------------------------------------------------------------------------
    {
        "id": "admin-access",
        "category": "account",
        "contexts": ["global", "account", "admin"],
        "actions": ["open_account", "open_ai_pipeline_admin"],
        "related_articles": ["account-profile", "account-security", "platform-navigation"],
        "en": {
            "title": "Single-Admin Architecture and Protected Areas",
            "intents": [
                "understanding the single admin access model",
                "protected administrative areas in geolyse",
                "why multi-user roles are not used",
                "accessing administrative system controls",
            ],
            "keywords": ["admin access", "single-admin", "roles", "permissions", "protected routes", "system admin"],
            "suggested_prompts": [
                "How does the single-admin model work in GEOlyse?",
                "What protected administrative areas exist in the platform?",
            ],
            "short_answer": "GEOlyse operates on a streamlined single-admin architectural foundation, providing one designated administrator with full operational, audit, and diagnostic authority without multi-tenant role complexity.",
            "steps": [
                "Sign in with the primary administrator credentials to unlock all operational modules and system configuration panels.",
                "Manage project lifecycles: create projects, customize crawl boundaries, trigger multi-criteria pipeline audits, and generate publication-ready formal reports.",
                "Access the AI Pipeline Admin screen to examine underlying LLM evaluation prompt templates, stage activation toggles, and criteria weightings.",
                "Open the Site Fetch Admin sandbox to diagnose ad-hoc URL extraction and perform manual test evaluations on isolated web pages.",
                "Oversee institutional data retention rules, benchmark cluster comparisons, and system maintenance tasks.",
            ],
            "what_happens_next": "All platform modifications, audit triggers, and report generations execute under the authoritative context of the single authenticated administrator.",
            "important_notes": [
                "GEOlyse intentionally avoids complex multi-tenant workspaces, user invitations, and hierarchical role-based access control (RBAC) tiers.",
                "The single-admin design provides maximum operational clarity and prevents inadvertent data cross-contamination between competing departments.",
                "Infrastructure variables, AI provider API secrets, and database credentials remain secured at the host environment layer outside the web UI.",
            ],
        },
        "de": {
            "title": "Single-Admin-Architektur und geschützte Bereiche",
            "intents": [
                "das single admin modell verstehen",
                "geschuetzte administrative bereiche in geolyse",
                "warum keine mandanten oder rollen existieren",
                "zugriff auf administrative systemsteuerungen",
            ],
            "keywords": ["admin zugang", "single admin", "rollen", "berechtigungen", "geschuetzte routen", "systemadmin"],
            "suggested_prompts": [
                "Wie funktioniert das Single-Admin-Modell in GEOlyse?",
                "Welche geschuetzten administrativen Bereiche gibt es in der Plattform?",
            ],
            "short_answer": "GEOlyse basiert auf einer schlanken Single-Admin-Architektur, bei der ein zentraler Administrator die uneingeschränkte Steuerungs- und Diagnosekontrolle ohne den Overhead von Mandantenrollen ausübt.",
            "steps": [
                "Melden Sie sich mit den Hauptadministrator-Zugangsdaten an, um alle Plattformmodule und geschützten Steuerungsbereiche freizuschalten.",
                "Steuern Sie den gesamten Projektlebenszyklus: Neue Domains anlegen, Crawl-Tiefen festlegen, Analysen anstoßen und PDF-Prüfberichte generieren.",
                "Öffnen Sie den Bereich KI-Pipeline-Administration, um Prompt-Vorlagen für LLM-Prüfungen, Kriterienzuordnungen und Pipeline-Phasen einzusehen.",
                "Nutzen Sie den Bereich Site-Fetch-Admin zur gezielten Fehlerdiagnose und Durchführung manueller KI-Evaluierungen auf isolierten Webseiten.",
                "Verwalten Sie Aufbewahrungsfristen für Analysedaten, bereinigen Sie Chat-Verläufe und konfigurieren Sie vergleichende Benchmark-Cluster.",
            ],
            "what_happens_next": "Sämtliche Konfigurationen, Audits und Berichtsexporte werden verbindlich unter den Rechten des angemeldeten Systemadministrators ausgeführt.",
            "important_notes": [
                "GEOlyse verzichtet bewusst auf Multi-Tenant-Teams, Einladungslinks und mehrstufige Rollenkonzepte (RBAC) zur Reduzierung von Komplexität.",
                "Dieser geradlinige Aufbau minimiert administrative Fehler und verhindert versehentliche Datenüberschneidungen zuverlässig.",
                "Server-Umgebungsvariablen, Datenbankverbindungen und KI-API-Schlüssel bleiben auf Betriebssystemebene geschützt und sind nicht über die Oberfläche editierbar.",
            ],
        },
    },
]


def generate_all() -> None:
    output_root = Path("product-help/content")
    generated_count = 0

    for item in ARTICLES_DATA:
        article_id = item["id"]
        category = item["category"]
        contexts = item["contexts"]
        actions = item["actions"]
        related = item["related_articles"]

        for locale in ["en", "de"]:
            data = item[locale]
            metadata = {
                "id": article_id,
                "version": 1,
                "title": data["title"],
                "locale": locale,
                "visibility": "authenticated",
                "contexts": contexts,
                "intents": data["intents"],
                "keywords": data["keywords"],
                "suggested_prompts": data["suggested_prompts"],
                "actions": actions,
                "related_articles": related,
                "last_reviewed": "2026-09-05",
            }
            body = build_body(
                short_answer=data["short_answer"],
                steps=data["steps"],
                what_happens_next=data["what_happens_next"],
                important_notes=data["important_notes"],
            )
            target_file = make_article(
                category=category,
                metadata=metadata,
                body=body,
                base_dir=output_root,
            )
            generated_count += 1

    print(f"\nSuccessfully generated {generated_count} articles.")

    # Now validate all generated articles using validate_catalog
    print("\nValidating catalog with validate_catalog...")
    counts = validate_catalog(output_root)
    print(f"Validation successful! Counts per locale: {counts}")


if __name__ == "__main__":
    generate_all()
