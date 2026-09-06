#!/usr/bin/env python3
"""
Generator and validator script for Projects (13 topics) and URL Scope (14 topics)
product help articles in English and German (54 files total).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from packages.core.product_help.actions import ACTION_REGISTRY
from packages.core.product_help.schemas import HelpArticleMetadata
from packages.core.product_help.loader import REQUIRED_HEADINGS
from scratch.builder_utils import format_frontmatter, make_article

# ---------------------------------------------------------------------------
# Master Data Definitions for all 27 topics
# ---------------------------------------------------------------------------

ARTICLES: list[dict[str, Any]] = [
    # =======================================================================
    # PROJECTS (13 topics)
    # =======================================================================
    {
        "id": "projects-overview",
        "category": "projects",
        "en": {
            "title": "Projects Overview and Catalog",
            "contexts": ["global", "projects"],
            "intents": [
                "view projects",
                "manage project catalog",
                "browse websites in geolyse",
                "access all projects",
            ],
            "keywords": [
                "projects overview",
                "catalog",
                "websites",
                "active projects",
                "project list",
                "audit properties",
            ],
            "suggested_prompts": [
                "Where can I see all my configured projects in GEOlyse?",
                "How is the projects catalog organized?",
            ],
            "actions": ["open_projects", "open_create_project"],
            "related_articles": ["create-project", "project-list-and-search"],
            "body": """## Short answer

The Projects catalog serves as the central directory for every website configured in GEOlyse, displaying real-time status badges, latest GEO scores, and direct entry points for auditing.

## Steps

1. Select **Projects** from the main sidebar navigation.
2. Review the aggregated catalog view showing all registered website properties as cards or table rows.
3. Use the status filter controls to toggle between Active, Inactive, and Archived projects.
4. Click on any project card or row to enter its dedicated Project Overview dashboard.
5. Click the **Create Project** button in the header whenever you need to register a new website for evaluation.

## What happens next?

Selecting a project opens its comprehensive workspace containing GEO score radar charts, crawl history, and actionable recommendations. If you choose to create a new project, you will be directed to the setup form to enter a canonical root URL and baseline crawl parameters.

## Important notes

- Every project represents an independent web property evaluated against the six canonical criteria.
- In GEOlyse's single-admin architecture, all configured projects are centrally managed without multi-tenant workspace fragmentation.
- Deleting a benchmark cluster never deletes its member projects; all project records remain intact in the catalog.""",
        },
        "de": {
            "title": "Projektübersicht und Katalog",
            "contexts": ["global", "projects"],
            "intents": [
                "projekte ansehen",
                "projektkatalog verwalten",
                "websites durchsuchen",
                "alle projekte aufrufen",
            ],
            "keywords": [
                "projektübersicht",
                "katalog",
                "websites",
                "aktive projekte",
                "projektliste",
                "audit-bereich",
            ],
            "suggested_prompts": [
                "Wo sehe ich alle konfigurierten Projekte in GEOlyse?",
                "Wie ist der Projektkatalog strukturiert?",
            ],
            "actions": ["open_projects", "open_create_project"],
            "related_articles": ["create-project", "project-list-and-search"],
            "body": """## Short answer

Der Projektkatalog ist das zentrale Verzeichnis aller in GEOlyse eingerichteten Websites und zeigt Status-Badges, aktuelle GEO-Scores sowie direkte Einstiegspunkte für Audits an.

## Steps

1. Wählen Sie in der Hauptnavigation der Seitenleiste den Eintrag **Projekte** aus.
2. Prüfen Sie die tabellarische oder kartenbasierte Übersicht aller registrierten Webauftritte.
3. Nutzen Sie die Statusfilter, um gezielt zwischen aktiven, inaktiven oder archivierten Projekten zu wechseln.
4. Klicken Sie auf eine Projektzeile oder eine Karte, um das jeweilige Projekt-Dashboard zu öffnen.
5. Klicken Sie auf die Schaltfläche **Neues Projekt**, um eine neue Domain zur Analyse hinzuzufügen.

## What happens next?

Das Auswählen eines Projekts führt Sie direkt in die Projektübersicht mit detaillierten Radar-Diagrammen zu den sechs Kriterien, Crawl-Historien und Handlungsempfehlungen. Beim Anlegen eines neuen Projekts werden Sie zur Eingabe der Start-URL und grundlegender Crawl-Parameter geleitet.

## Important notes

- Jedes Projekt repräsentiert eine eigenständige Website, die nach den sechs kanonischen Kriterien bewertet wird.
- Im Single-Admin-Modell von GEOlyse werden alle Projekte zentral verwaltet, ohne Aufteilung in Mandanten-Workspaces.
- Das Löschen eines Benchmark-Clusters löscht niemals die darin enthaltenen Projekte; die Projektdaten bleiben vollständig erhalten.""",
        },
    },
    {
        "id": "create-project",
        "category": "projects",
        "en": {
            "title": "Creating a New Project",
            "contexts": ["global", "projects"],
            "intents": [
                "create project",
                "add new website",
                "start website audit",
                "register domain",
            ],
            "keywords": [
                "create project",
                "new project",
                "register website",
                "domain setup",
                "root url",
                "audit setup",
            ],
            "suggested_prompts": [
                "How do I create a new project in GEOlyse?",
                "What information is needed to start a website audit?",
            ],
            "actions": ["open_create_project", "open_projects"],
            "related_articles": ["project-required-details", "url-validation"],
            "body": """## Short answer

Creating a new project registers a website property in GEOlyse, validates its canonical root URL, and prepares the platform to run automated Generative Engine Optimization audits.

## Steps

1. Navigate to the Projects catalog from the primary sidebar navigation.
2. Click the **Create Project** button located in the top action bar.
3. Enter a distinctive project name representing the organization or website.
4. Provide the canonical root URL starting with http:// or https://.
5. Optionally configure initial crawl scope parameters such as maximum pages or path filters.
6. Click **Create Project** to save the record and establish the project.

## What happens next?

GEOlyse creates the project record with an Active status and opens the Project Overview dashboard. From this dashboard, you can trigger an initial pipeline run to execute URL discovery, content extraction, PDF processing, and multi-criteria AI evaluation.

## Important notes

- The root URL must point to a publicly accessible HTTP or HTTPS domain without file extensions or query parameters.
- Under GEOlyse's single-admin architecture, all created projects are immediately available to the administrator.
- Copilot can assist you in reviewing required project settings but cannot create or delete projects autonomously.""",
        },
        "de": {
            "title": "Neues Projekt erstellen",
            "contexts": ["global", "projects"],
            "intents": [
                "projekt erstellen",
                "neue website hinzufügen",
                "website audit starten",
                "domain registrieren",
            ],
            "keywords": [
                "projekt erstellen",
                "neues projekt",
                "website registrieren",
                "domain einrichten",
                "start url",
                "audit setup",
            ],
            "suggested_prompts": [
                "Wie erstelle ich ein neues Projekt in GEOlyse?",
                "Welche Angaben sind nötig, um ein Website-Audit zu starten?",
            ],
            "actions": ["open_create_project", "open_projects"],
            "related_articles": ["project-required-details", "url-validation"],
            "body": """## Short answer

Das Erstellen eines neuen Projekts registriert eine Website in GEOlyse, validiert die kanonische Start-URL und bereitet das System auf automatisierte GEO-Analysen vor.

## Steps

1. Navigieren Sie über die Seitenleiste zum Menüpunkt **Projekte**.
2. Klicken Sie in der oberen Aktionsleiste auf die Schaltfläche **Neues Projekt**.
3. Vergeben Sie einen eindeutigen Projektnamen für die Organisation oder den Webauftritt.
4. Tragen Sie die kanonische Start-URL beginnend mit http:// oder https:// ein.
5. Konfigurieren Sie bei Bedarf optionale Crawl-Parameter wie Seitenlimits oder Pfadfilter.
6. Klicken Sie auf **Projekt erstellen**, um das Projekt zu speichern.

## What happens next?

GEOlyse legt das Projekt mit dem Status Aktiv an und öffnet die Projektübersicht. Dort können Sie die erste Analyse starten, die URL-Erkennung, Textextraktion, PDF-Verarbeitung und KI-Bewertung durchführt.

## Important notes

- Die Start-URL muss öffentlich über HTTP oder HTTPS erreichbar sein und darf keine Parameter oder Dateiendungen enthalten.
- Im Single-Admin-Modell stehen neu angelegte Projekte direkt zentral zur Verfügung.
- Copilot kann Sie bei der Vorbereitung unterstützen, darf jedoch aus Sicherheitsgründen keine Projekte eigenständig anlegen oder löschen.""",
        },
    },
    {
        "id": "project-required-details",
        "category": "projects",
        "en": {
            "title": "Required Project Details",
            "contexts": ["projects"],
            "intents": [
                "project required fields",
                "mandatory project details",
                "what inputs are needed for a project",
                "required project setup",
            ],
            "keywords": [
                "required details",
                "mandatory fields",
                "project name",
                "root url",
                "canonical domain",
                "setup requirements",
            ],
            "suggested_prompts": [
                "What fields are mandatory when creating a project in GEOlyse?",
                "Can I modify required project details later?",
            ],
            "actions": ["open_create_project", "open_project_settings"],
            "related_articles": ["create-project", "url-validation"],
            "body": """## Short answer

Every GEOlyse project requires exactly two mandatory fields during setup: a unique Project Name and a valid, canonical Root URL. All other crawl settings are optional.

## Steps

1. Open the project creation screen or navigate to Project Settings for an existing project.
2. In the **Project Name** input field, enter a descriptive title between 3 and 100 characters.
3. In the **Root URL** field, supply the fully qualified domain address beginning with http:// or https://.
4. Verify that the URL specifies a valid hostname without trailing path segments or query parameters.
5. Review optional parameters like crawl depth or allowed subdomains before saving.
6. Click **Save** or **Create Project** to store the validated project details.

## What happens next?

The platform verifies field constraints and persists the project record in the database. You can proceed directly to the project dashboard or adjust additional crawl limits before launching audits.

## Important notes

- The Project Name and Root URL anchor all reporting breadcrumbs, benchmark comparisons, and crawler traversal.
- You can edit the project name at any time in Project Settings without impacting historical crawl scores.
- Changing the root URL of an existing project will alter the crawl boundary for future runs.""",
        },
        "de": {
            "title": "Erforderliche Projektdaten",
            "contexts": ["projects"],
            "intents": [
                "erforderliche felder projekt",
                "pflichtangaben projekt",
                "welche daten für projekt nötig",
                "projektangaben setup",
            ],
            "keywords": [
                "pflichtfelder",
                "erforderliche angaben",
                "projektname",
                "start-url",
                "kanonische domain",
                "setup-anforderungen",
            ],
            "suggested_prompts": [
                "Welche Pflichtfelder müssen beim Erstellen eines Projekts ausgefüllt werden?",
                "Kann ich die erforderlichen Projektdaten später noch bearbeiten?",
            ],
            "actions": ["open_create_project", "open_project_settings"],
            "related_articles": ["create-project", "url-validation"],
            "body": """## Short answer

Jedes Projekt in GEOlyse erfordert bei der Erstellung genau zwei Pflichtfelder: einen eindeutigen Projektnamen und eine gültige, kanonische Start-URL. Alle weiteren Einstellungen sind optional.

## Steps

1. Rufen Sie die Maske zur Projekterstellung auf oder öffnen Sie die Projekteinstellungen eines bestehenden Projekts.
2. Tragen Sie in das Feld **Projektname** eine aussagekräftige Bezeichnung mit 3 bis 100 Zeichen ein.
3. Geben Sie in das Feld **Start-URL** die vollständige Domain-Adresse ein, beginnend mit http:// oder https://.
4. Stellen Sie sicher, dass die URL einen gültigen Hostnamen ohne Dateiendungen oder Abfrageparameter enthält.
5. Prüfen Sie optionale Einstellungen wie Crawl-Tiefe oder erlaubte Subdomains vor dem Speichern.
6. Klicken Sie auf **Projekt erstellen** oder **Speichern**, um die Eingaben zu bestätigen.

## What happens next?

Das System validiert die Eingaben und speichert den Projektdatensatz in der Datenbank. Anschließend können Sie die Projektübersicht öffnen oder den Crawl-Umfang weiter verfeinern.

## Important notes

- Der Projektname und die Start-URL bilden das Fundament für alle Berichte, Benchmark-Vergleiche und die Linkerkennung.
- Den Projektnamen können Sie jederzeit in den Einstellungen ändern, ohne bestehende Analyseergebnisse zu verfälschen.
- Eine Änderung der Start-URL verschiebt die Crawl-Grenze für künftige Durchläufe.""",
        },
    },
    {
        "id": "url-validation",
        "category": "projects",
        "en": {
            "title": "Root URL Validation Rules",
            "contexts": ["projects", "urls"],
            "intents": [
                "url validation rules",
                "why is my url invalid",
                "root url format requirement",
                "domain validation in geolyse",
            ],
            "keywords": [
                "url validation",
                "canonical url",
                "protocol scheme",
                "hostname format",
                "syntax check",
                "http https",
            ],
            "suggested_prompts": [
                "Why is my project root URL rejected as invalid?",
                "What URL format does GEOlyse require for project setup?",
            ],
            "actions": ["open_create_project", "open_project_settings"],
            "related_articles": ["project-required-details", "unsupported-url"],
            "body": """## Short answer

GEOlyse validates root URLs to guarantee they use supported HTTP or HTTPS protocols, resolve to valid fully qualified domain names, and contain no malformed parameters.

## Steps

1. Check that your URL starts with a supported scheme: either `https://` or `http://`.
2. Ensure the domain portion consists of a valid hostname or fully qualified domain name with a standard top-level domain.
3. Remove any trailing file paths such as `/index.html`, query strings like `?ref=home`, or fragment hashes like `#top`.
4. Check that no non-standard characters or unencoded spaces exist within the address.
5. Paste the cleaned root URL into the input field and observe the validation feedback.

## What happens next?

When validation succeeds, the input border displays a green confirmation status and the submission button activates. The crawler uses this sanitized URL as the primary seed for sitemap discovery and internal link traversal.

## Important notes

- Protocols such as `ftp://`, `mailto:`, `tel:`, and `javascript:` are explicitly rejected by the validator.
- Localhost addresses (`http://localhost`) and private IP ranges cannot be crawled by public analysis workers.
- If your website enforces HTTPS redirection, enter the canonical `https://` address directly to avoid unnecessary redirect hops.""",
        },
        "de": {
            "title": "Validierungsregeln für Start-URLs",
            "contexts": ["projects", "urls"],
            "intents": [
                "url validierungsregeln",
                "warum ist start url ungültig",
                "format start url geolyse",
                "domain validierung",
            ],
            "keywords": [
                "url validierung",
                "kanonische url",
                "protokoll",
                "hostname format",
                "syntaxprüfung",
                "http https",
            ],
            "suggested_prompts": [
                "Warum wird meine Start-URL als ungültig abgelehnt?",
                "Welches URL-Format verlangt GEOlyse bei der Projekteinrichtung?",
            ],
            "actions": ["open_create_project", "open_project_settings"],
            "related_articles": ["project-required-details", "unsupported-url"],
            "body": """## Short answer

GEOlyse prüft Start-URLs streng, um sicherzustellen, dass standardkonforme HTTP- oder HTTPS-Protokolle verwendet werden, ein gültiger Hostname vorliegt und fehlerhafte Parameter vermieden werden.

## Steps

1. Prüfen Sie, ob die URL mit einem gültigen Schema beginnt: `https://` oder `http://`.
2. Vergewissern Sie sich, dass die Adresse einen auflösbaren Hostnamen mit anerkannter Top-Level-Domain enthält.
3. Entfernen Sie Dateipfade wie `/index.html`, Abfrageparameter wie `?session=123` und Fragment-Hashes wie `#main`.
4. Stellen Sie sicher, dass keine Sonderzeichen oder unvollständigen Leerzeichen enthalten sind.
5. Fügen Sie die bereinigte URL in das Eingabefeld ein und achten Sie auf die Bestätigungsanzeige.

## What happens next?

Nach erfolgreicher Validierung schaltet das Formular die Schaltfläche zum Speichern frei. Der Crawler nutzt diese Start-URL als Haupt-Seed für Sitemaps und die interne Linkextraktion.

## Important notes

- Protokolle wie `ftp://`, `mailto:`, `tel:` oder Skripte werden vom Validator grundsätzlich abgewiesen.
- Lokale Adressen wie `localhost` oder interne IP-Adressen können von den Pipeline-Workern nicht erreicht werden.
- Verwendet Ihre Website eine automatische Weiterleitung auf HTTPS, tragen Sie direkt die sichere `https://`-Adresse ein.""",
        },
    },
    {
        "id": "project-list-and-search",
        "category": "projects",
        "en": {
            "title": "Searching and Filtering Projects",
            "contexts": ["global", "projects"],
            "intents": [
                "search projects",
                "filter project list",
                "find project in catalog",
                "sort projects by score",
            ],
            "keywords": [
                "project search",
                "filter projects",
                "status filter",
                "sort projects",
                "catalog search",
                "search bar",
            ],
            "suggested_prompts": [
                "How can I quickly find a specific project in the catalog?",
                "How do I filter projects by active, inactive, or archived status?",
            ],
            "actions": ["open_projects"],
            "related_articles": ["projects-overview", "missing-project"],
            "body": """## Short answer

The Projects screen includes real-time search across project names and domains, paired with status filters to instantly isolate Active, Inactive, or Archived properties.

## Steps

1. Open the **Projects** view from the primary sidebar navigation.
2. Locate the search bar positioned above the project table or grid.
3. Enter any part of the project name or root domain to filter matching records dynamically.
4. Use the status tabs or filter dropdown to switch between **All**, **Active**, **Inactive**, and **Archived** projects.
5. Click any column header to sort projects alphabetically, by latest GEO score, or by recent audit date.

## What happens next?

The catalog updates instantaneously to display only projects matching your combined search terms and status criteria. Selecting any matching row takes you directly to that project's overview dashboard.

## Important notes

- The search query matches both the user-facing project name and the underlying root domain string.
- If a project does not appear in your search results, verify that your status filter is not currently set to Active only.
- In GEOlyse's single-admin architecture, all existing projects across the platform are searchable in this unified view.""",
        },
        "de": {
            "title": "Projekte suchen und filtern",
            "contexts": ["global", "projects"],
            "intents": [
                "projekte suchen",
                "projektliste filtern",
                "projekt im katalog finden",
                "projekte nach score sortieren",
            ],
            "keywords": [
                "projektsuche",
                "projekte filtern",
                "statusfilter",
                "projekte sortieren",
                "katalogsuche",
                "suchleiste",
            ],
            "suggested_prompts": [
                "Wie finde ich ein bestimmtes Projekt im Katalog am schnellsten?",
                "Wie filtere ich Projekte nach aktiv, inaktiv oder archiviert?",
            ],
            "actions": ["open_projects"],
            "related_articles": ["projects-overview", "missing-project"],
            "body": """## Short answer

Die Projektansicht bietet eine Echtzeitsuche nach Namen und Domains sowie Statusfilter, um aktive, inaktive oder archivierte Webauftritte sofort einzugrenzen.

## Steps

1. Öffnen Sie die Ansicht **Projekte** über die Hauptnavigation.
2. Finden Sie die Suchleiste im oberen Bereich der Projektliste.
3. Tippen Sie Teile des Projektnamens oder der Domain ein, um die Liste in Echtzeit zu filtern.
4. Schalten Sie über die Status-Reiter zwischen **Alle**, **Aktiv**, **Inaktiv** und **Archiviert** um.
5. Klicken Sie auf die Spaltenüberschriften, um Projekte alphabetisch, nach aktuellem GEO-Score oder nach Datum zu sortieren.

## What happens next?

Die Tabelle aktualisiert sich ohne Neuladen und zeigt ausschließlich passende Einträge an. Durch Klick auf eine Zeile gelangen Sie unmittelbar in das zugehörige Projekt-Dashboard.

## Important notes

- Der Suchfilter durchsucht sowohl den frei vergebenen Projektnamen als auch die registrierte Domain.
- Wird ein gesuchtes Projekt nicht angezeigt, prüfen Sie, ob der Filter versehentlich auf aktive Projekte eingeschränkt ist.
- Im Single-Admin-System von GEOlyse sind sämtliche Projekte der Plattform in dieser zentralen Ansicht auffindbar.""",
        },
    },
    {
        "id": "missing-project",
        "category": "projects",
        "en": {
            "title": "Locating a Missing Project",
            "contexts": ["projects"],
            "intents": [
                "find missing project",
                "cannot find my project",
                "where did my project go",
                "locate archived project",
            ],
            "keywords": [
                "missing project",
                "archived project",
                "status filter",
                "hidden project",
                "recover project",
                "project search",
            ],
            "suggested_prompts": [
                "Why is my project not showing up in the project list?",
                "How do I find a project that was archived?",
            ],
            "actions": ["open_projects"],
            "related_articles": ["project-list-and-search", "archive-project"],
            "body": """## Short answer

When a project seems missing from the catalog, it has typically been archived or filtered out by an active status selector rather than permanently deleted.

## Steps

1. Navigate to the **Projects** screen from the main navigation menu.
2. Clear any active text from the search input bar to reset the text filter.
3. Check the status filter buttons; by default, the screen often filters for **Active** projects only.
4. Select the **All** or **Archived** tab to expose projects in inactive or archived states.
5. If the project appears with an **Archived** badge, click on its row to open its dashboard.
6. Open **Project Settings** and click **Restore Project** if you wish to return it to the active catalog.

## What happens next?

Adjusting your status filter reveals all archived and inactive projects. Restoring a project instantly returns it to the default active catalog with all historical audit scores and findings intact.

## Important notes

- GEOlyse never automatically deletes projects; records persist until an administrator executes a confirmed deletion in settings.
- Deleting a benchmark cluster never deletes member projects; they remain available in the project catalog.
- Copilot has safety boundaries that prevent it from deleting projects or modifying status without administrative consent.""",
        },
        "de": {
            "title": "Fehlende Projekte auffinden",
            "contexts": ["projects"],
            "intents": [
                "fehlendes projekt finden",
                "finde mein projekt nicht",
                "wo ist mein projekt",
                "archiviertes projekt finden",
            ],
            "keywords": [
                "fehlendes projekt",
                "archiviertes projekt",
                "statusfilter",
                "ausgeblendetes projekt",
                "projekt wiederherstellen",
                "katalogsuche",
            ],
            "suggested_prompts": [
                "Warum erscheint mein Projekt nicht in der Projektliste?",
                "Wie finde ich ein Projekt, das archiviert wurde?",
            ],
            "actions": ["open_projects"],
            "related_articles": ["project-list-and-search", "archive-project"],
            "body": """## Short answer

Wenn ein Projekt in der Übersicht fehlt, wurde es in der Regel archiviert oder durch einen aktiven Statusfilter ausgeblendet, anstatt gelöscht worden zu sein.

## Steps

1. Öffnen Sie die Ansicht **Projekte** über die primäre Seitenleiste.
2. Löschen Sie eventuell vorhandenen Text im Suchfeld, um den Textfilter zurückzusetzen.
3. Kontrollieren Sie den aktiven Statusfilter; standardmäßig werden häufig nur **Aktive** Projekte eingeblendet.
4. Wählen Sie den Reiter **Alle** oder **Archiviert**, um inaktive und archivierte Einträge anzuzeigen.
5. Erscheint das gesuchte Projekt mit dem Status **Archiviert**, klicken Sie darauf, um es zu öffnen.
6. Navigieren Sie zu den **Projekteinstellungen** und klicken Sie auf **Projekt wiederherstellen**, um es zu reaktivieren.

## What happens next?

Durch Umschalten der Filter werden archivierte Projekte sichtbar. Bei einer Reaktivierung wird das Projekt wieder im aktiven Katalog gelistet, wobei alle früheren Analysedaten erhalten bleiben.

## Important notes

- GEOlyse löscht niemals automatisch Projekte; Daten bleiben dauerhaft gespeichert, bis eine manuelle Löschung bestätigt wird.
- Das Entfernen eines Benchmark-Clusters löscht niemals die zugehörigen Projekte aus dem Katalog.
- Copilot kann Projekte aus Sicherheitsgründen weder selbstständig löschen noch ohne Bestätigung archivieren.""",
        },
    },
    {
        "id": "project-overview",
        "category": "projects",
        "en": {
            "title": "Project Overview Dashboard",
            "contexts": ["projects"],
            "intents": [
                "view project dashboard",
                "project overview screen",
                "check project metrics",
                "inspect project geo score",
            ],
            "keywords": [
                "project overview",
                "dashboard",
                "customizable widgets",
                "score card",
                "canonical criteria",
                "edit mode",
            ],
            "suggested_prompts": [
                "What metrics are shown on the Project Overview dashboard?",
                "How can I customize the widgets on my project dashboard?",
            ],
            "actions": ["open_project_overview", "open_project_settings"],
            "related_articles": ["projects-overview", "project-settings"],
            "body": """## Short answer

The Project Overview is the primary control center for an individual website, displaying overall GEO scores, the six canonical criteria, crawl volume, and customizable metric widgets.

## Steps

1. Open **Projects** and click on your target website property.
2. Review the top headline card displaying the overall 0–100 GEO score and performance band.
3. Examine the radar and breakdown charts for the six canonical criteria: Coverage, Evidence, Coherence, Clarity, Authority, and Citation.
4. Inspect summary cards showing discovered URLs, analyzed pages, linked PDFs, and open recommendations.
5. Click **Customize Dashboard** to enter edit mode, where you can drag, resize, add, or remove widgets.
6. Click **Done Editing** to exit edit mode and save your customized dashboard arrangement.

## What happens next?

Layout customizations are persisted automatically in your browser's local storage for this project scope. From this screen, you can click action buttons to start a new analysis, review research findings, or open project settings.

## Important notes

- Metrics on this dashboard reflect the synthesis results of the latest completed analysis run.
- If a pipeline run is currently in progress, a status banner indicates the active execution stage.
- Dashboard customization is local to your administrative browser environment and does not overwrite shared project parameters.""",
        },
        "de": {
            "title": "Projekt-Dashboard Übersicht",
            "contexts": ["projects"],
            "intents": [
                "projekt dashboard aufrufen",
                "projektübersicht ansehen",
                "projektmetriken prüfen",
                "geo score im projekt prüfen",
            ],
            "keywords": [
                "projekt-dashboard",
                "übersicht",
                "anpassbare widgets",
                "score-karte",
                "kanonische kriterien",
                "bearbeitungsmodus",
            ],
            "suggested_prompts": [
                "Welche Metriken zeigt das Projekt-Dashboard an?",
                "Wie kann ich die Widgets auf meinem Projekt-Dashboard anpassen?",
            ],
            "actions": ["open_project_overview", "open_project_settings"],
            "related_articles": ["projects-overview", "project-settings"],
            "body": """## Short answer

Die Projektübersicht ist das zentrale Dashboard einer Website und visualisiert den Gesamt-GEO-Score, die sechs kanonischen Kriterien, Crawl-Zahlen und anpassbare Widgets.

## Steps

1. Rufen Sie den Bereich **Projekte** auf und wählen Sie die gewünschte Website aus.
2. Betrachten Sie die Hauptkarte mit dem berechneten GEO-Gesamt-Score (0–100) und der Einstufung.
3. Prüfen Sie die Auswertungen zu den sechs Kriterien: Coverage, Evidence, Coherence, Clarity, Authority und Citation.
4. Überblicken Sie Kennzahlen zu erkannten URLs, analysierten Seiten, PDFs und offenen Empfehlungen.
5. Klicken Sie auf **Dashboard anpassen**, um Widgets per Drag-and-Drop zu verschieben, zu skalieren oder hinzuzufügen.
6. Wählen Sie **Fertig**, um den Bearbeitungsmodus zu beenden und das Layout zu sichern.

## What happens next?

Ihre individuellen Widget-Anordnungen werden automatisch im LocalStorage des Browsers gespeichert. Von diesem Dashboard aus können Sie direkt neue Analysen starten oder zu den Recherche-Ergebnissen wechseln.

## Important notes

- Alle Metriken basieren auf den Ergebnissen des zuletzt erfolgreich abgeschlossenen Pipeline-Laufs.
- Läuft gerade eine Analyse, informiert ein Banner in Echtzeit über die aktuelle Verarbeitungsphase.
- Dashboard-Anpassungen betreffen die lokale Darstellung im Browser und verändern keine Backend-Einstellungen.""",
        },
    },
    {
        "id": "project-settings",
        "category": "projects",
        "en": {
            "title": "Configuring Project Settings",
            "contexts": ["projects"],
            "intents": [
                "configure project settings",
                "edit project parameters",
                "change crawl limits and scope",
                "manage project configuration",
            ],
            "keywords": [
                "project settings",
                "configuration",
                "crawl limits",
                "scope rules",
                "allowed hosts",
                "lifecycle settings",
            ],
            "suggested_prompts": [
                "Where can I adjust crawl limits and path rules for a project?",
                "How do I configure project settings in GEOlyse?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["project-identity", "crawl-limits"],
            "body": """## Short answer

Project Settings allows administrators to configure project identity, define URL inclusion and exclusion rules, manage crawl depth and limits, and control project lifecycle actions.

## Steps

1. Select the desired project from the **Projects catalog**.
2. Click the **Settings** tab located in the project navigation bar.
3. Use the sidebar navigation within settings to browse **Identity**, **Crawl Scope**, and **Lifecycle Actions**.
4. Update parameters such as allowed hostnames, path inclusion prefixes, or the maximum URL limit.
5. Review destructive options in the danger zone if you intend to archive or permanently delete the property.
6. Click **Save Changes** at the bottom of the section to commit your updated configuration.

## What happens next?

New configuration settings apply immediately to all subsequent pipeline runs. Historical analysis runs, past scores, and formal reports remain unchanged to preserve audit reproducibility across historical benchmarks.

## Important notes

- Modifying crawl scope settings directly influences which pages are fetched during the next audit run.
- Excluding URLs or reducing crawl limits in settings will never delete existing project data or historical audit logs.
- Only authenticated administrators have permission to modify project settings in GEOlyse's single-admin model.""",
        },
        "de": {
            "title": "Projekteinstellungen konfigurieren",
            "contexts": ["projects"],
            "intents": [
                "projekteinstellungen konfigurieren",
                "projektparameter bearbeiten",
                "crawl limits und scope anpassen",
                "projektkonfiguration verwalten",
            ],
            "keywords": [
                "projekteinstellungen",
                "konfiguration",
                "crawl-limits",
                "umfangsregeln",
                "erlaubte hosts",
                "lebenszyklus-einstellungen",
            ],
            "suggested_prompts": [
                "Wo kann ich Crawl-Limits und Pfadregeln für ein Projekt anpassen?",
                "Wie konfiguriere ich Projekteinstellungen in GEOlyse?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["project-identity", "crawl-limits"],
            "body": """## Short answer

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
- Im Single-Admin-Modell von GEOlyse sind Änderungen an den Einstellungen dem authentifizierten Administrator vorbehalten.""",
        },
    },
    {
        "id": "project-identity",
        "category": "projects",
        "en": {
            "title": "Managing Project Identity",
            "contexts": ["projects"],
            "intents": [
                "manage project identity",
                "change project name",
                "update project domain",
                "rename website in geolyse",
            ],
            "keywords": [
                "project identity",
                "rename project",
                "project name",
                "canonical root url",
                "domain update",
                "branding",
            ],
            "suggested_prompts": [
                "How do I rename an existing project in GEOlyse?",
                "Can I update the canonical root URL of a project?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["project-settings", "url-validation"],
            "body": """## Short answer

Project Identity settings govern the human-readable display name, descriptive notes, and canonical root domain URL associated with your web property.

## Steps

1. Open your project and select the **Settings** tab.
2. Navigate to the **General Identity** section at the top of the settings page.
3. Edit the **Project Name** field to reflect updated branding, institutional naming, or audit targets.
4. Inspect the **Canonical Root URL** field if the target domain has migrated or changed protocols.
5. Provide optional administrative notes describing the scope or organizational owner of the project.
6. Click **Save Project Identity** to apply and persist your updates.

## What happens next?

The updated project name is immediately reflected across navigation breadcrumbs, benchmark comparison matrices, report headers, and dashboard widgets throughout the platform.

## Important notes

- Renaming a project is completely safe and does not modify past audit scores or historical run records.
- Altering the canonical root URL redefines the crawl boundary for future runs and may cause existing URL trees to be treated as out of scope.
- Root URLs must always adhere to strict validation rules including valid HTTP or HTTPS protocol schemes.""",
        },
        "de": {
            "title": "Projektidentität verwalten",
            "contexts": ["projects"],
            "intents": [
                "projektidentität verwalten",
                "projektnamen ändern",
                "projektdomain aktualisieren",
                "website umbenennen",
            ],
            "keywords": [
                "projektidentität",
                "projekt umbenennen",
                "projektname",
                "start-url",
                "domain anpassen",
                "branding",
            ],
            "suggested_prompts": [
                "Wie kann ich ein bestehendes Projekt in GEOlyse umbenennen?",
                "Kann ich die Start-URL eines bestehenden Projekts aktualisieren?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["project-settings", "url-validation"],
            "body": """## Short answer

Die Projektidentität umfasst den frei wählbaren Anzeigenamen, optionale Beschreibungen und die kanonische Start-URL des registrierten Webauftritts.

## Steps

1. Öffnen Sie Ihr Projekt und wechseln Sie auf den Reiter **Einstellungen**.
2. Rufen Sie den oberen Abschnitt **Allgemeine Identität** auf der Seite auf.
3. Ändern Sie das Feld **Projektname**, um Rebrandings, neue Fakultäten oder veränderte Audit-Zwecke abzubilden.
4. Prüfen und bearbeiten Sie das Feld **Kanonische Start-URL**, falls die Domain migriert oder auf HTTPS umgestellt wurde.
5. Ergänzen Sie bei Bedarf organisatorische Notizen für die Dokumentation des Webauftritts.
6. Klicken Sie auf **Projektidentität speichern**, um die Änderungen zu sichern.

## What happens next?

Der neue Name wird umgehend in der Seitennavigation, in formalen Berichten, Benchmark-Tabellen und Dashboard-Widgets systemweit übernommen.

## Important notes

- Eine Namensänderung ist risikofrei und verändert weder historische Analysen noch bestehende GEO-Scores.
- Das Ändern der Start-URL verschiebt den Gültigkeitsbereich des Crawlers für künftige Läufe maßgeblich.
- Auch bei nachträglichen Änderungen muss die Start-URL stets den formalen Validierungsregeln für HTTP oder HTTPS genügen.""",
        },
    },
    {
        "id": "project-status",
        "category": "projects",
        "en": {
            "title": "Project Lifecycle Statuses",
            "contexts": ["projects"],
            "intents": [
                "understand project status",
                "active inactive archived project",
                "change project state",
                "project lifecycle meaning",
            ],
            "keywords": [
                "project status",
                "active",
                "inactive",
                "archived",
                "lifecycle",
                "operational state",
            ],
            "suggested_prompts": [
                "What does my project status mean?",
                "What is the difference between Active, Inactive, and Archived projects?",
            ],
            "actions": ["open_project_settings", "open_projects"],
            "related_articles": ["archive-project", "project-status-vs-analysis-status"],
            "body": """## Short answer

A project has one of three distinct lifecycle states: Active, Inactive, or Archived. These states dictate audit eligibility and visibility in the catalog.

## Steps

1. Navigate to **Projects** and select the project to inspect its current status badge.
2. Open **Project Settings** and scroll to the **Project Lifecycle** section.
3. Review the current status: **Active** allows scheduling and runs, **Inactive** pauses analysis, and **Archived** places the project into read-only cold storage.
4. Select a new status from the dropdown controls or click the designated transition button.
5. Confirm the status change to apply it.

## What happens next?

Active projects can initiate pipeline runs at any time. Inactive projects maintain their dashboards and data but reject new audit triggers. Archived projects are hidden from default views and protected against modifications.

## Important notes

- Project status is completely separate from pipeline run status (such as Queued, Running, Completed, or Failed).
- Changing status to Inactive or Archived never deletes historical data, page evaluations, or formal reports.
- You can restore an Archived or Inactive project to Active status whenever auditing needs resume.""",
        },
        "de": {
            "title": "Projekt-Lebenszyklus-Status",
            "contexts": ["projects"],
            "intents": [
                "projektstatus verstehen",
                "aktiv inaktiv archiviert projekt",
                "projektstatus ändern",
                "bedeutung projektstatus",
            ],
            "keywords": [
                "projektstatus",
                "aktiv",
                "inaktiv",
                "archiviert",
                "lebenszyklus",
                "betriebszustand",
            ],
            "suggested_prompts": [
                "Was bedeutet der aktuelle Status meines Projekts?",
                "Worin liegt der Unterschied zwischen aktiven, inaktiven und archivierten Projekten?",
            ],
            "actions": ["open_project_settings", "open_projects"],
            "related_articles": ["archive-project", "project-status-vs-analysis-status"],
            "body": """## Short answer

Jedes Projekt befindet sich in einem von drei Lebenszyklus-Zuständen: Aktiv, Inaktiv oder Archiviert. Dieser Status steuert die Durchführbarkeit von Analysen und die Sichtbarkeit im Katalog.

## Steps

1. Rufen Sie **Projekte** auf und wählen Sie das Projekt, um das Status-Badge einzusehen.
2. Wechseln Sie in die **Projekteinstellungen** zum Bereich **Projekt-Lebenszyklus**.
3. Überprüfen Sie den aktuellen Status: **Aktiv** erlaubt Audits, **Inaktiv** pausiert neue Läufe, **Archiviert** schützt Daten schreibgeschützt.
4. Wählen Sie den gewünschten Zielstatus aus den Optionen aus oder nutzen Sie die entsprechende Aktionsschaltfläche.
5. Bestätigen Sie die Statusänderung im Dialogfenster, um den Wechsel zu vollziehen.

## What happens next?

Aktive Projekte können jederzeit neue manuelle oder zeitgesteuerte Analysen starten. Inaktive Projekte behalten alle Dashboards und Daten, blockieren jedoch neue Läufe. Archivierte Projekte werden in Standardansichten ausgeblendet und vor versehentlichen Änderungen geschützt.

## Important notes

- Der Projektstatus ist strikt vom Pipelinestatus einzelner Läufe (wie Wartend, Läuft, Abgeschlossen, Fehlgeschlagen) zu unterscheiden.
- Das Umschalten auf Inaktiv oder Archiviert löscht zu keinem Zeitpunkt historische Daten, Seitenbefunde oder Berichte.
- Sie können archivierte oder inaktive Projekte jederzeit wieder auf Aktiv setzen, um Audits nahtlos fortzusetzen.""",
        },
    },
    {
        "id": "archive-project",
        "category": "projects",
        "en": {
            "title": "Archiving and Restoring Projects",
            "contexts": ["projects"],
            "intents": [
                "archive project",
                "restore archived project",
                "unarchive project",
                "hide project without deleting",
            ],
            "keywords": [
                "archive project",
                "restore project",
                "unarchive",
                "read-only",
                "preserve data",
                "lifecycle",
            ],
            "suggested_prompts": [
                "How do I archive a project in GEOlyse?",
                "How can I restore an archived project?",
            ],
            "actions": ["open_project_settings", "open_projects"],
            "related_articles": ["project-status", "delete-project"],
            "body": """## Short answer

Archiving a project moves it into a preserved, read-only state, hiding it from default listings while keeping all historical scores, page audits, and reports fully accessible.

## Steps

1. Navigate to the project you wish to archive and open **Project Settings**.
2. Scroll down to the **Project Lifecycle** or **Danger Zone** section.
3. Click the **Archive Project** button.
4. Confirm the action in the prompt dialog.
5. To restore the project later, go to **Projects**, select the **Archived** filter, open the project, and click **Restore Project** in settings.

## What happens next?

The project is labeled as Archived. It will not execute scheduled audits and is excluded from active benchmark comparisons, but all findings and historical runs remain safely stored and readable.

## Important notes

- Archiving is completely reversible and does not delete any underlying crawl data or reports.
- Always prefer archiving over deletion when you need to preserve institutional compliance records.
- Copilot cannot delete or archive projects on its own without direct administrative confirmation.""",
        },
        "de": {
            "title": "Projekte archivieren und wiederherstellen",
            "contexts": ["projects"],
            "intents": [
                "projekt archivieren",
                "archiviertes projekt wiederherstellen",
                "projekt dearchivieren",
                "projekt ausblenden ohne löschen",
            ],
            "keywords": [
                "projekt archivieren",
                "projekt wiederherstellen",
                "dearchivieren",
                "schreibgeschützt",
                "daten erhalten",
                "lebenszyklus",
            ],
            "suggested_prompts": [
                "Wie archiviere ich ein Projekt in GEOlyse?",
                "Wie kann ich ein archiviertes Projekt wiederherstellen?",
            ],
            "actions": ["open_project_settings", "open_projects"],
            "related_articles": ["project-status", "delete-project"],
            "body": """## Short answer

Das Archivieren versetzt ein Projekt in einen schreibgeschützten Ruhezustand, blendet es aus Standardlisten aus und bewahrt sämtliche historischen Scores, Audits und Berichte vollständig auf.

## Steps

1. Öffnen Sie das betreffende Projekt und wechseln Sie auf den Reiter **Einstellungen**.
2. Scrollen Sie nach unten zum Bereich **Projekt-Lebenszyklus** bzw. zur **Gefahrenzone**.
3. Klicken Sie auf die Schaltfläche **Projekt archivieren**.
4. Bestätigen Sie den Vorgang im angezeigten Sicherheitsdialog.
5. Zur Reaktivierung filtern Sie die Projektliste nach dem Status **Archiviert**, öffnen das Projekt und klicken in den Einstellungen auf **Projekt wiederherstellen**.

## What happens next?

Das Projekt erhält das Status-Badge Archiviert. Es führt keine geplanten Crawls mehr durch und wird aus aktiven Benchmark-Vergleichen ausgeklammert, bleibt jedoch mitsamt allen Detailbefunden, PDF-Analysen und Berichten vollständig lesbar.

## Important notes

- Die Archivierung ist jederzeit verlustfrei umkehrbar und löscht keinerlei Daten aus der Datenbank.
- Es wird dringend empfohlen, inaktive Projekte zu archivieren statt dauerhaft zu löschen, um Audit-Nachweise für Compliance-Zwecke zu erhalten.
- Copilot darf aus Sicherheitsgründen Projekte weder eigenständig archivieren noch löschen.""",
        },
    },
    {
        "id": "delete-project",
        "category": "projects",
        "en": {
            "title": "Permanently Deleting a Project",
            "contexts": ["projects"],
            "intents": [
                "delete project",
                "permanently remove project",
                "erase website project",
                "cascade delete project data",
            ],
            "keywords": [
                "delete project",
                "permanent deletion",
                "cascade delete",
                "danger zone",
                "data erasure",
                "irreversible",
            ],
            "suggested_prompts": [
                "How do I permanently delete a project and all its data?",
                "What happens to crawl history when a project is deleted?",
            ],
            "actions": ["open_project_settings", "open_projects"],
            "related_articles": ["archive-project", "project-status"],
            "body": """## Short answer

Deleting a project permanently erases the project record, crawl scope definitions, page findings, PDF snapshots, score histories, and generated reports from the database.

## Steps

1. Open the project you intend to delete and navigate to the **Settings** tab.
2. Scroll to the **Danger Zone** located at the bottom of the settings screen.
3. Click the **Delete Project** button.
4. Read the warning prompt carefully and type the exact project name to confirm deletion.
5. Click **Permanently Delete** to finalize the operation.

## What happens next?

GEOlyse executes a cascading database deletion, removing all associated URLs, content snapshots, evaluation records, and task recommendations. You are redirected to the Projects catalog.

## Important notes

- Project deletion is irreversible and cannot be undone; consider archiving if you may need historical data.
- Copilot has hardcoded safety boundaries and will refuse requests to delete projects.
- Deleting a benchmark cluster never deletes its member projects, but deleting a project removes it from all associated benchmark clusters.""",
        },
        "de": {
            "title": "Projekt dauerhaft löschen",
            "contexts": ["projects"],
            "intents": [
                "projekt löschen",
                "projekt dauerhaft entfernen",
                "website daten löschen",
                "kaskadierendes löschen",
            ],
            "keywords": [
                "projekt löschen",
                "dauerhafte löschung",
                "kaskadierend",
                "gefahrenzone",
                "datenentfernung",
                "unwiderruflich",
            ],
            "suggested_prompts": [
                "Wie lösche ich ein Projekt und all seine Daten endgültig?",
                "Was passiert mit der Crawl-Historie, wenn ein Projekt gelöscht wird?",
            ],
            "actions": ["open_project_settings", "open_projects"],
            "related_articles": ["archive-project", "project-status"],
            "body": """## Short answer

Das Löschen eines Projekts entfernt den Projektdatensatz mitsamt Crawl-Umfang, Seitenbefunden, PDF-Snapshots, Score-Historien und generierten Berichten unwiderruflich aus der Datenbank.

## Steps

1. Rufen Sie das zu löschende Projekt auf und öffnen Sie den Reiter **Einstellungen**.
2. Scrollen Sie nach unten zum Abschnitt **Gefahrenzone** am Ende der Einstellungsseite.
3. Klicken Sie auf die rote Schaltfläche **Projekt löschen**.
4. Lesen Sie die Sicherheitswarnung aufmerksam durch und tippen Sie den genauen Projektnamen zur Bestätigung ein.
5. Klicken Sie auf **Dauerhaft löschen**, um den Vorgang endgültig auszuführen.

## What happens next?

Das System führt eine kaskadierende Bereinigung aller verknüpften URLs, Textextrakte, KI-Bewertungen und Aufgaben aus der Datenbank durch. Sie werden danach automatisch zurück zur Projektübersicht geleitet.

## Important notes

- Die Löschung ist absolut endgültig und kann nicht rückgängig gemacht werden; nutzen Sie bei Zweifeln die Archivierung.
- Copilot besitzt strenge Sicherheitsgrenzen und wird Anweisungen zum Löschen von Projekten ausnahmslos verweigern.
- Das Löschen eines Benchmark-Clusters löscht niemals Projekte, doch das Löschen eines Projekts entfernt dieses aus allen zugeordneten Clustern.""",
        },
    },
    {
        "id": "project-status-vs-analysis-status",
        "category": "projects",
        "en": {
            "title": "Project Status vs. Analysis Pipeline Status",
            "contexts": ["projects", "analysis"],
            "intents": [
                "difference project and analysis status",
                "project status vs pipeline status",
                "why is project active but run failed",
                "understand status indicators",
            ],
            "keywords": [
                "project status",
                "pipeline status",
                "active inactive archived",
                "queued running completed failed",
                "lifecycle vs execution",
                "status difference",
            ],
            "suggested_prompts": [
                "What is the difference between project status and analysis status?",
                "Why does my project say Active even though the latest run failed?",
            ],
            "actions": ["open_projects", "open_project_overview"],
            "related_articles": ["project-status", "projects-overview"],
            "body": """## Short answer

Project status describes the administrative lifecycle of a web property (Active, Inactive, Archived), whereas analysis status reflects the real-time execution state of a specific pipeline run (Queued, Running, Completed, Failed).

## Steps

1. Observe the **Project Status** badge on the Projects catalog or Project Settings to verify whether audits are permitted.
2. Navigate to **Project Overview** or **Analysis History** to inspect individual pipeline execution runs.
3. Review the **Pipeline Status** indicator for the latest run to monitor current processing stages.
4. If a pipeline run indicates **Failed**, inspect run logs to troubleshoot crawler timeouts or rate limits, knowing the project itself remains **Active**.
5. Trigger a new analysis run whenever you are ready, without altering project lifecycle settings.

## What happens next?

A project remains in Active status regardless of individual pipeline outcomes. When a new run completes successfully, new score data replaces previous run findings on the dashboard.

## Important notes

- A failed pipeline run never deactivates, archives, or deletes your project.
- Excluding URLs from crawl scope changes future crawl boundaries but has zero effect on project status.
- Deleting a benchmark cluster never alters the project status or pipeline history of member projects.""",
        },
        "de": {
            "title": "Projektstatus vs. Analyse-Pipelinestatus",
            "contexts": ["projects", "analysis"],
            "intents": [
                "unterschied projekt und analysestatus",
                "projektstatus vs pipelinestatus",
                "warum projekt aktiv aber lauf fehlgeschlagen",
                "statusanzeigen verstehen",
            ],
            "keywords": [
                "projektstatus",
                "pipelinestatus",
                "aktiv inaktiv archiviert",
                "wartend läuft abgeschlossen fehlgeschlagen",
                "lebenszyklus vs ausführung",
                "statusunterschied",
            ],
            "suggested_prompts": [
                "Was ist der Unterschied zwischen Projektstatus und Analysestatus?",
                "Warum steht mein Projekt auf Aktiv, obwohl der letzte Lauf fehlgeschlagen ist?",
            ],
            "actions": ["open_projects", "open_project_overview"],
            "related_articles": ["project-status", "projects-overview"],
            "body": """## Short answer

Der Projektstatus beschreibt den administrativen Lebenszyklus (Aktiv, Inaktiv, Archiviert), während der Analysestatus den Ausführungszustand eines Pipeline-Laufs (Wartend, Läuft, Abgeschlossen, Fehlgeschlagen) angibt.

## Steps

1. Prüfen Sie das Badge **Projektstatus** im Projektkatalog oder in den Einstellungen, um die Audit-Bereitschaft zu sehen.
2. Rufen Sie die **Projektübersicht** oder die **Analyse-Historie** auf, um einzelne Durchläufe einzusehen.
3. Kontrollieren Sie den **Pipelinestatus** des letzten Laufs, um die aktuelle Verarbeitungsphase zu prüfen.
4. Zeigt ein Lauf den Status **Fehlgeschlagen**, analysieren Sie die Logs; das Projekt selbst bleibt weiterhin unbeeinträchtigt **Aktiv**.
5. Starten Sie bei Bedarf einen neuen Lauf, ohne Änderungen am Projektstatus vornehmen zu müssen.

## What happens next?

Das Projekt bleibt unabhängig vom Ausgang einzelner Durchläufe aktiv. Sobald ein neuer Lauf erfolgreich abschließt, werden die aktuellen Scores und Empfehlungen auf dem Dashboard aktualisiert.

## Important notes

- Ein fehlgeschlagener Pipeline-Lauf führt niemals dazu, dass ein Projekt deaktiviert oder gelöscht wird.
- Das Ausschließen von URLs verändert den Crawl-Umfang, berührt den Projektstatus jedoch zu keinem Zeitpunkt.
- Das Löschen eines Benchmark-Clusters ändert weder den Projektstatus noch die Analyse-Historie der enthaltenen Projekte.""",
        },
    },

    # =======================================================================
    # URL SCOPE & MANAGEMENT (14 topics)
    # =======================================================================
    {
        "id": "url-scope-overview",
        "category": "urls",
        "en": {
            "title": "URL Scope Overview",
            "contexts": ["urls", "projects"],
            "intents": [
                "url scope overview",
                "how crawl scope works",
                "manage project urls",
                "url inclusion and exclusion rules",
            ],
            "keywords": [
                "url scope",
                "crawl scope",
                "discovered urls",
                "included urls",
                "excluded urls",
                "url management",
            ],
            "suggested_prompts": [
                "How does URL scoping work in GEOlyse?",
                "What is the difference between discovered, included, and excluded URLs?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["add-url-to-project-scope", "url-discovery"],
            "body": """## Short answer

URL Scope defines the exact boundaries of web pages and PDF documents evaluated by GEOlyse, dividing addresses into discovered, manually included, and excluded categories.

## Steps

1. Open your project and select the **Settings** tab, then navigate to **Crawl Scope**.
2. Review the **Discovered URLs** table populated through sitemap parsing and link discovery.
3. Check the **Included URLs** list to see paths explicitly targeted for comprehensive analysis.
4. Inspect the **Excluded URLs** list to see pages deliberately bypassed during crawls.
5. Add prefix rules or adjust limits to refine the crawl boundaries before the next audit.

## What happens next?

During the next pipeline run, the discovery worker checks discovered hyperlinks against your inclusion and exclusion rules, fetching only approved pages for content and PDF analysis.

## Important notes

- Excluding URLs from the crawl scope never deletes the project or its existing audit records.
- URLs outside configured allowed hostnames are automatically ignored during discovery.
- Refining your URL scope focuses LLM evaluation tokens on the most strategic content pages.""",
        },
        "de": {
            "title": "Übersicht zum URL-Umfang",
            "contexts": ["urls", "projects"],
            "intents": [
                "übersicht url-umfang",
                "wie crawl scope funktioniert",
                "projekt urls verwalten",
                "url ein und ausschlussregeln",
            ],
            "keywords": [
                "url-umfang",
                "crawl-scope",
                "erkannte urls",
                "eingeschlossene urls",
                "ausgeschlossene urls",
                "url-verwaltung",
            ],
            "suggested_prompts": [
                "Wie funktioniert der URL-Umfang in GEOlyse?",
                "Was ist der Unterschied zwischen erkannten, eingeschlossenen und ausgeschlossenen URLs?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["add-url-to-project-scope", "url-discovery"],
            "body": """## Short answer

Der URL-Umfang definiert die exakten Grenzen für Seiten und PDF-Dokumente, die von GEOlyse analysiert werden, aufgeteilt in erkannte, eingeschlossene und ausgeschlossene URLs.

## Steps

1. Öffnen Sie Ihr Projekt, wechseln Sie in die **Einstellungen** und wählen Sie **Crawl-Umfang**.
2. Prüfen Sie die Liste der **Erkannten URLs**, die über Sitemaps und interne Links gefunden wurden.
3. Kontrollieren Sie die **Eingeschlossenen URLs**, die gezielt für die Analyse hinterlegt sind.
4. Betrachten Sie die **Ausgeschlossenen URLs**, die während des Crawls ignoriert werden.
5. Passen Sie Pfadregeln oder Limits an, um den Prüfungsumfang vor dem nächsten Lauf zu schärfen.

## What happens next?

Beim nächsten Analyselauf gleicht der Discovery-Worker gefundene Links mit den Umfangsregeln ab und lädt ausschließlich freigegebene Seiten und Dokumente zur Text- und KI-Bewertung.

## Important notes

- Das Ausschließen von URLs löscht niemals das Projekt oder bereits vorhandene Prüfdaten.
- URLs außerhalb der erlaubten Hostnamen werden bei der Erkennung automatisch verworfen.
- Ein präziser URL-Umfang schont Ressourcen und konzentriert die Analyse auf strategisch relevante Inhalte.""",
        },
    },
    {
        "id": "add-url-to-project-scope",
        "category": "urls",
        "en": {
            "title": "Adding URLs to Project Scope",
            "contexts": ["urls", "projects"],
            "intents": [
                "add url to scope",
                "manual url inclusion",
                "crawl specific page",
                "include new url for audit",
            ],
            "keywords": [
                "add url",
                "manual inclusion",
                "crawl scope",
                "target page",
                "priority url",
                "scope configuration",
            ],
            "suggested_prompts": [
                "How do I manually add a specific URL to my project audit?",
                "Can I audit pages that are not listed in my website sitemap?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["url-scope-overview", "remove-url-from-project-scope"],
            "body": """## Short answer

You can manually add specific web page or PDF URLs in Project Settings, ensuring high-priority landing pages or unlinked orphan documents are evaluated during audits.

## Steps

1. Open the target project and navigate to the **Settings** tab.
2. Select the **Crawl Scope** configuration section.
3. Locate the **Manual URLs** or **Included URLs** management table.
4. Click the **Add URL** button.
5. Enter the fully qualified URL (beginning with http:// or https://) matching the project's allowed hosts.
6. Click **Save** to confirm the addition.

## What happens next?

The added URL is marked as an explicit candidate for analysis. In the next pipeline run, the crawler prioritizes this address alongside sitemap entries, ensuring it is extracted and scored.

## Important notes

- Manually added URLs must belong to the domain or subdomains defined in Allowed Hosts.
- Adding a URL to the scope does not overwrite or delete existing project data.
- If the added URL is blocked by robots.txt, the crawler will not be able to fetch its HTML content.""",
        },
        "de": {
            "title": "URLs zum Projektumfang hinzufügen",
            "contexts": ["urls", "projects"],
            "intents": [
                "url zu scope hinzufügen",
                "manuelle url aufnahme",
                "bestimmte seite crawlen",
                "neue url für audit einschließen",
            ],
            "keywords": [
                "url hinzufügen",
                "manuelle aufnahme",
                "crawl-umfang",
                "zielseite",
                "prioritäre url",
                "scope-konfiguration",
            ],
            "suggested_prompts": [
                "Wie kann ich manuell eine bestimmte URL zur Analyse hinzufügen?",
                "Kann ich Seiten analysieren, die nicht in der Sitemap verlinkt sind?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["url-scope-overview", "remove-url-from-project-scope"],
            "body": """## Short answer

In den Projekteinstellungen können Sie gezielt Webseiten oder PDF-URLs manuell hinzufügen, damit wichtige Zielseiten oder verwaiste Dokumente zuverlässig erfasst werden.

## Steps

1. Öffnen Sie das gewünschte Projekt und wechseln Sie in den Reiter **Einstellungen**.
2. Wählen Sie den Bereich **Crawl-Umfang**.
3. Suchen Sie die Tabelle für **Manuelle URLs** bzw. **Eingeschlossene URLs**.
4. Klicken Sie auf die Schaltfläche **URL hinzufügen**.
5. Geben Sie die vollständige URL beginnend mit http:// oder https:// ein, passend zu den erlaubten Hosts.
6. Klicken Sie auf **Speichern**, um die Aufnahme zu bestätigen.

## What happens next?

Die URL wird als fester Bestandteil des Prüfumfangs gespeichert. Beim nächsten Durchlauf wird sie priorisiert abgerufen, analysiert und in die Kriterienbewertung einbezogen.

## Important notes

- Manuell hinzugefügte Adressen müssen zu den für das Projekt freigegebenen Hostnamen gehören.
- Das Hinzufügen einer URL überschreibt oder löscht zu keinem Zeitpunkt bestehende Projektdaten.
- Wird die hinzugefügte Seite durch die robots.txt blockiert, kann der Crawler ihren Inhalt nicht erfassen.""",
        },
    },
    {
        "id": "remove-url-from-project-scope",
        "category": "urls",
        "en": {
            "title": "Removing URLs from Project Scope",
            "contexts": ["urls", "projects"],
            "intents": [
                "remove url from scope",
                "exclude url from crawl",
                "skip page in audit",
                "ignore url during analysis",
            ],
            "keywords": [
                "remove url",
                "exclude url",
                "scope filtering",
                "skip page",
                "crawler exclusion",
                "scope management",
            ],
            "suggested_prompts": [
                "How do I exclude an unwanted URL from future crawl runs?",
                "Does removing a URL from scope delete my project?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["restore-excluded-url", "exclude-path-prefixes"],
            "body": """## Short answer

You can exclude unwanted URLs from future audit runs in Project Settings, preventing the crawler from fetching irrelevant landing pages, legal disclaimers, or duplicate content.

## Steps

1. Open your project and select **Settings**, then go to **Crawl Scope**.
2. Locate the URL you wish to remove within the Discovered URLs or Included URLs table.
3. Click the **Exclude** action button or remove icon next to the URL entry.
4. Verify that the URL status transitions to **Excluded**.
5. Alternatively, paste the exact URL into the manual exclusion input box and click **Save**.

## What happens next?

During subsequent pipeline runs, the crawler checks discovered links against the exclusion list and skips fetching or evaluating those addresses, preserving URL budget and analysis speed.

## Important notes

- Excluding a URL NEVER deletes your project, historical runs, or other project findings.
- Exclusions only impact future pipeline executions and can be reversed at any time.
- If you wish to exclude an entire directory of pages, consider using path prefix exclusions instead.""",
        },
        "de": {
            "title": "URLs aus dem Projektumfang entfernen",
            "contexts": ["urls", "projects"],
            "intents": [
                "url aus scope entfernen",
                "url von crawl ausschließen",
                "seite bei audit überspringen",
                "url bei analyse ignorieren",
            ],
            "keywords": [
                "url entfernen",
                "url ausschließen",
                "umfangsfilter",
                "seite überspringen",
                "crawler-ausschluss",
                "scope-verwaltung",
            ],
            "suggested_prompts": [
                "Wie schließe ich eine unerwünschte URL von künftigen Crawls aus?",
                "Wird mein Projekt gelöscht, wenn ich eine URL aus dem Umfang entferne?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["restore-excluded-url", "exclude-path-prefixes"],
            "body": """## Short answer

In den Projekteinstellungen können Sie unerwünschte URLs von künftigen Analyseläufen ausschließen, um irrelevante Seiten, Impressumsangaben oder Duplikate gezielt zu überspringen.

## Steps

1. Öffnen Sie das gewünschte Projekt, wählen Sie **Einstellungen** und rufen Sie den **Crawl-Umfang** auf.
2. Finden Sie die Ziel-URL in der Tabelle der erkannten oder manuell eingeschlossenen Adressen.
3. Klicken Sie neben dem Eintrag auf das Symbol bzw. die Schaltfläche **Ausschließen**.
4. Überprüfen Sie in der Liste, dass die URL nun den Status **Ausgeschlossen** erhält.
5. Alternativ tragen Sie die exakte URL in das Eingabefeld für manuelle Ausschlüsse ein und speichern die Ansicht.

## What happens next?

Bei künftigen Durchläufen gleicht der Crawler gefundene Links mit der Ausschlussliste ab und überspringt diese Adressen vollständig, was die Analysedauer verkürzt und wertvolle KI-Tokens spart.

## Important notes

- Das Ausschließen einer URL löscht NIEMALS das Projekt, historische Läufe, bestehende Scores oder sonstige Projektdaten.
- Ausschlüsse wirken sich ausschließlich auf zukünftige Pipeline-Läufe aus und können jederzeit wieder aufgehoben werden.
- Um ganze Ordnerstrukturen auszuschließen, empfiehlt sich die Nutzung von Pfad-Präfix-Ausschlüssen anstelle einzelner URLs.""",
        },
    },
    {
        "id": "restore-excluded-url",
        "category": "urls",
        "en": {
            "title": "Restoring Excluded URLs",
            "contexts": ["urls", "projects"],
            "intents": [
                "restore excluded url",
                "unexclude url",
                "re-enable page for crawl",
                "include previously excluded page",
            ],
            "keywords": [
                "restore url",
                "re-enable url",
                "unexclude",
                "crawl scope",
                "scope recovery",
                "included list",
            ],
            "suggested_prompts": [
                "How do I restore a URL that was previously excluded from analysis?",
                "Where can I see all currently excluded URLs for my project?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["remove-url-from-project-scope", "url-scope-overview"],
            "body": """## Short answer

Restoring an excluded URL clears its exclusion status, allowing GEOlyse's crawler to discover, fetch, and evaluate the page during subsequent pipeline runs.

## Steps

1. Open your project and navigate to the **Settings** tab.
2. Select the **Crawl Scope** view.
3. Filter the URL scope table by the **Excluded** status tab or locate the Excluded URLs list.
4. Find the specific web page or document address you want to re-enable.
5. Click the **Restore** or **Include** button beside the URL record.
6. Click **Save Changes** to update the crawl configuration.

## What happens next?

The address is returned to the active candidate pool. During the next analysis execution, the crawler will fetch the page, extract text, and compute updated criterion scores.

## Important notes

- Restoring a URL does not launch an immediate crawl; you must trigger a new analysis run to generate fresh findings.
- If the restored URL is blocked by a global path exclusion rule or robots.txt, it will still be skipped by the crawler.
- Restoring URLs does not alter or delete existing project data.""",
        },
        "de": {
            "title": "Ausgeschlossene URLs wiederherstellen",
            "contexts": ["urls", "projects"],
            "intents": [
                "ausgeschlossene url wiederherstellen",
                "url wieder einschließen",
                "seite wieder für crawl freigeben",
                "zuvor ausgeschlossene seite aufnehmen",
            ],
            "keywords": [
                "url wiederherstellen",
                "url reaktivieren",
                "wieder einschließen",
                "crawl-umfang",
                "scope-wiederherstellung",
                "eingeschlossene liste",
            ],
            "suggested_prompts": [
                "Wie stelle ich eine zuvor ausgeschlossene URL wieder für die Analyse her?",
                "Wo sehe ich alle aktuell ausgeschlossenen URLs meines Projekts?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["remove-url-from-project-scope", "url-scope-overview"],
            "body": """## Short answer

Das Wiederherstellen einer ausgeschlossenen URL hebt deren Sperre auf, sodass die Seite bei zukünftigen Pipeline-Läufen wieder erfasst, gecrawlt und anhand der Kriterien bewertet wird.

## Steps

1. Öffnen Sie Ihr Projekt und wechseln Sie in den Reiter **Einstellungen**.
2. Rufen Sie die Konfiguration für den **Crawl-Umfang** auf.
3. Filtern Sie die Tabelle nach dem Status **Ausgeschlossen**, um alle derzeit gesperrten URLs einzusehen.
4. Suchen Sie die Webadresse oder das PDF-Dokument, das Sie reaktivieren möchten.
5. Klicken Sie neben dem Eintrag auf **Wiederherstellen** bzw. **Einschließen**.
6. Speichern Sie die Änderungen ab, um die Konfiguration für zukünftige Audits zu sichern.

## What happens next?

Die Adresse kehrt in den aktiven Adresspool zurück. Beim nächsten Analyselauf wird sie wieder regulär abgerufen, textuell erfasst und in das Kriterien-Scoring der Plattform einbezogen.

## Important notes

- Das Wiederherstellen startet keinen sofortigen Crawl; ein neuer Durchlauf muss manuell oder per Zeitplan gestartet werden.
- Gilt für die URL weiterhin ein allgemeiner Pfadausschluss oder ein robots.txt-Verbot, bleibt sie beim Crawl blockiert.
- Das Reaktivieren von URLs verändert oder löscht zu keinem Zeitpunkt bestehende Projektdaten oder Berichte.""",
        },
    },
    {
        "id": "include-path-prefixes",
        "category": "urls",
        "en": {
            "title": "Including Path Prefixes",
            "contexts": ["urls", "projects"],
            "intents": [
                "include path prefixes",
                "restrict crawl to directory",
                "target specific folder",
                "whitelist url paths",
            ],
            "keywords": [
                "include prefix",
                "path filter",
                "whitelist paths",
                "directory crawl",
                "targeted audit",
                "path rules",
            ],
            "suggested_prompts": [
                "How do I restrict my audit to specific sections like /study-programs?",
                "Can I use path prefixes to focus the crawler on key directory trees?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["exclude-path-prefixes", "url-scope-overview"],
            "body": """## Short answer

Including path prefixes restricts GEOlyse's crawler to only process URLs matching specified directory subpaths, enabling highly targeted audits of core website sections.

## Steps

1. Open Project Settings and scroll to the **Crawl Scope** section.
2. Locate the **Include Path Prefixes** configuration field.
3. Enter the relative directory path you wish to audit, such as `/study-programs` or `/faculty/research/`.
4. Enter multiple prefixes on separate lines to target several distinct sections.
5. Click **Save Changes** to commit your path whitelist.

## What happens next?

During URL discovery, the crawler evaluates every candidate link. Any link whose path does not start with one of the configured inclusion prefixes is automatically discarded.

## Important notes

- If no inclusion prefixes are specified, GEOlyse crawls all reachable paths across the allowed hostnames.
- Path prefixes must start with a leading forward slash (`/`) to match directory structures accurately.
- Using path inclusions never deletes previously analyzed pages or historical audit reports.""",
        },
        "de": {
            "title": "Pfad-Präfixe einschließen",
            "contexts": ["urls", "projects"],
            "intents": [
                "pfad-präfixe einschließen",
                "crawl auf verzeichnis beschränken",
                "bestimmten ordner prüfen",
                "url-pfad whitelist",
            ],
            "keywords": [
                "präfix einschließen",
                "pfadfilter",
                "whitelist pfad",
                "verzeichnis-crawl",
                "gezieltes audit",
                "pfadregeln",
            ],
            "suggested_prompts": [
                "Wie beschränke ich die Analyse auf Bereiche wie /studium?",
                "Kann ich Pfad-Präfixe nutzen, um den Crawler auf Kernbereiche zu fokussieren?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["exclude-path-prefixes", "url-scope-overview"],
            "body": """## Short answer

Durch das Einschließen von Pfad-Präfixen beschränken Sie den Crawler auf festgelegte Unterverzeichnisse, was zielgerichtete Audits für akademische oder geschäftliche Kernbereiche ermöglicht.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und scrollen Sie zum Bereich **Crawl-Umfang**.
2. Finden Sie das Eingabefeld **Pfad-Präfixe einschließen**.
3. Tragen Sie den relativen Pfad ein, den Sie analysieren möchten, beispielsweise `/studium` oder `/fakultaet/forschung/`.
4. Geben Sie mehrere Pfade jeweils in einer separaten Zeile ein, um verschiedene relevante Bereiche zu erfassen.
5. Klicken Sie am Ende des Abschnitts auf **Änderungen speichern**, um die Positivliste zu aktivieren.

## What happens next?

Während der Linkerkennung prüft der Crawler jeden gefundenen Link. Entspricht der Pfad keinem der hinterlegten Präfixe, wird die Adresse automatisch verworfen und nicht heruntergeladen.

## Important notes

- Sind keine Präfixe definiert, erfasst GEOlyse automatisch alle erreichbaren Pfade der erlaubten Hostnamen.
- Pfad-Präfixe müssen mit einem führenden Schrägstrich (`/`) beginnen, um mit der URL-Hierarchie korrekt abgeglichen zu werden.
- Das Filtern von Pfaden schränkt nur künftige Durchläufe ein und löscht niemals zuvor analysierte Seiten oder Berichte.""",
        },
    },
    {
        "id": "exclude-path-prefixes",
        "category": "urls",
        "en": {
            "title": "Excluding Path Prefixes",
            "contexts": ["urls", "projects"],
            "intents": [
                "exclude path prefixes",
                "skip directory in crawl",
                "blacklist url paths",
                "ignore news or login sections",
            ],
            "keywords": [
                "exclude prefix",
                "path blacklist",
                "skip directory",
                "crawler filter",
                "ignore paths",
                "crawl scope",
            ],
            "suggested_prompts": [
                "How do I prevent the crawler from visiting sections like /news or /archive?",
                "Can I exclude administrative and login paths from analysis?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["include-path-prefixes", "remove-url-from-project-scope"],
            "body": """## Short answer

Excluding path prefixes instructs GEOlyse to skip entire directories, preventing the crawler from analyzing high-churn news feeds, calendar listings, user logins, or legacy archives.

## Steps

1. Open Project Settings and navigate to the **Crawl Scope** panel.
2. Locate the **Exclude Path Prefixes** configuration area.
3. Enter directory patterns you wish to bypass, such as `/news/`, `/events/`, or `/admin/`.
4. Enter each prefix on its own line to create separate matching rules across the site hierarchy.
5. Review the list to confirm that no core content sections are accidentally excluded.
6. Click **Save Changes** before launching your next analysis run.

## What happens next?

When the crawler encounters links that match any excluded prefix, it discards them immediately, preventing unnecessary HTML downloads and saving valuable LLM evaluation tokens.

## Important notes

- Exclusion rules take strict priority over automated link discovery and sitemap entries.
- Excluded paths never delete your project, prior completed runs, or other project data.
- Ensure that essential landing pages do not share an excluded prefix to avoid unintentional audit gaps.""",
        },
        "de": {
            "title": "Pfad-Präfixe ausschließen",
            "contexts": ["urls", "projects"],
            "intents": [
                "pfad-präfixe ausschließen",
                "verzeichnis bei crawl überspringen",
                "pfad blacklist url",
                "news oder login bereiche ignorieren",
            ],
            "keywords": [
                "präfix ausschließen",
                "pfad-blacklist",
                "verzeichnis überspringen",
                "crawler-filter",
                "pfade ignorieren",
                "crawl-umfang",
            ],
            "suggested_prompts": [
                "Wie verhindere ich, dass der Crawler Bereiche wie /news oder /archiv durchsucht?",
                "Kann ich Administrations- und Login-Pfade von der Analyse ausschließen?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["include-path-prefixes", "remove-url-from-project-scope"],
            "body": """## Short answer

Das Ausschließen von Pfad-Präfixen weist GEOlyse an, ganze Verzeichnisse wie dynamische News-Feeds, Kalender, interne Logins oder Archive beim Crawl zu überspringen.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und rufen Sie den Bereich **Crawl-Umfang** auf.
2. Suchen Sie das Textfeld **Pfad-Präfixe ausschließen**.
3. Geben Sie Pfadmuster ein, die ignoriert werden sollen, etwa `/news/`, `/events/` oder `/admin/`.
4. Tragen Sie jedes Präfix in eine eigene Zeile ein, um separate Regeln für die Verzeichnisstruktur zu definieren.
5. Prüfen Sie die Liste, damit keine wichtigen Inhaltsseiten versehentlich ausgeschlossen werden.
6. Klicken Sie auf **Änderungen speichern**, bevor Sie den nächsten Analyselauf starten.

## What happens next?

Trifft der Crawler auf Links mit einem dieser Präfixe, werden diese umgehend verworfen. Dadurch werden unnötige Downloads vermieden und Rechenkapazitäten für relevante Inhalte geschont.

## Important notes

- Ausschlussregeln besitzen stets strikten Vorrang vor der automatischen Linkerkennung und Sitemaps.
- Das Ausschließen von Pfaden löscht niemals das Projekt, frühere Läufe oder sonstige Projektdaten.
- Achten Sie darauf, dass wichtige Landingpages nicht unter ein versehentlich zu weit gefasstes Ausschluss-Präfix fallen.""",
        },
    },
    {
        "id": "allowed-hosts-and-subdomains",
        "category": "urls",
        "en": {
            "title": "Allowed Hosts and Subdomains",
            "contexts": ["urls", "projects"],
            "intents": [
                "configure allowed hosts",
                "crawl subdomains in project",
                "multi-domain crawl scope",
                "allow external hostnames",
            ],
            "keywords": [
                "allowed hosts",
                "subdomains",
                "hostname whitelist",
                "cross-domain crawl",
                "domain scope",
                "crawl boundary",
            ],
            "suggested_prompts": [
                "Can GEOlyse crawl subdomains like research.example.com?",
                "How do I add additional allowed hostnames to my project?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["url-scope-overview", "crawl-limits"],
            "body": """## Short answer

By default, GEOlyse restricts crawls to the exact root domain hostname. You can configure Allowed Hosts to permit crawling across specific subdomains and related organizational hosts.

## Steps

1. Open Project Settings and scroll to the **Crawl Scope** section.
2. Locate the **Allowed Hosts and Subdomains** setting panel.
3. Review the primary root host automatically added during project creation.
4. Add secondary hostnames or subdomains (e.g., `research.example.edu` or `library.example.edu`) to the list.
5. Click **Save Changes** to update the host whitelist.

## What happens next?

During link discovery, hyperlinks targeting listed subdomains are treated as internal project pages rather than external links, allowing the crawler to follow and evaluate them.

## Important notes

- External links to domains not present in the Allowed Hosts list are ignored.
- If a subdomain represents a distinct institutional property with separate branding, consider creating a standalone project for it.
- Updating allowed hosts does not delete previously audited content or existing project records.""",
        },
        "de": {
            "title": "Erlaubte Hosts und Subdomains",
            "contexts": ["urls", "projects"],
            "intents": [
                "erlaubte hosts konfigurieren",
                "subdomains im projekt crawlen",
                "multi-domain crawl scope",
                "externe hostnamen freigeben",
            ],
            "keywords": [
                "erlaubte hosts",
                "subdomains",
                "host-whitelist",
                "domainübergreifender crawl",
                "domain-scope",
                "crawl-grenze",
            ],
            "suggested_prompts": [
                "Kann GEOlyse auch Subdomains wie forschung.example.de crawlen?",
                "Wie füge ich zusätzliche erlaubte Hostnamen zu meinem Projekt hinzu?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["url-scope-overview", "crawl-limits"],
            "body": """## Short answer

Standardmäßig beschränkt GEOlyse den Crawl auf den Hostnamen der Start-URL. Über Erlaubte Hosts können Sie gezielt Subdomains und verwandte Hostnamen für die Analyse freigeben.

## Steps

1. Rufen Sie die **Projekteinstellungen** auf und navigieren Sie zu **Crawl-Umfang**.
2. Finden Sie das Konfigurationsfeld **Erlaubte Hosts und Subdomains**.
3. Prüfen Sie den primären Hostnamen, der beim Erstellen des Projekts automatisch hinterlegt wurde.
4. Tragen Sie weitere Subdomains (wie `forschung.example.de` oder `bibliothek.example.de`) in die Liste ein.
5. Bestätigen Sie jeden Eintrag und klicken Sie auf **Änderungen speichern**, um die Whitelist zu sichern.

## What happens next?

Bei der Linkerkennung werden Hyperlinks zu diesen Subdomains als interne Projektseiten gewertet und zur Extraktion eingeplant, anstatt als externe Links verworfen zu werden.

## Important notes

- Links zu Domains außerhalb dieser Liste werden vom Crawler niemals verfolgt und als extern eingestuft.
- Bildet eine Subdomain einen völlig eigenständigen Auftritt mit eigener Redaktion, empfiehlt sich ein separates Projekt.
- Das Erweitern der erlaubten Hosts löscht keinerlei bestehende Projektdaten oder frühere Analyseergebnisse.""",
        },
    },
    {
        "id": "crawl-limits",
        "category": "urls",
        "en": {
            "title": "Managing Crawl Limits",
            "contexts": ["urls", "projects"],
            "intents": [
                "manage crawl limits",
                "set maximum urls per run",
                "configure page cap",
                "adjust crawler budget",
            ],
            "keywords": [
                "crawl limits",
                "max urls",
                "page cap",
                "crawler budget",
                "crawl quota",
                "pipeline limits",
            ],
            "suggested_prompts": [
                "What is the maximum number of URLs GEOlyse can crawl in one run?",
                "How do I adjust the page limit for a project audit?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["crawl-depth", "project-settings"],
            "body": """## Short answer

Crawl limits establish boundaries on the maximum number of web pages and PDF documents GEOlyse will fetch and analyze during a single pipeline run.

## Steps

1. Open Project Settings and navigate to the **Crawl Parameters** section.
2. Locate the **Maximum URLs per Run** input field.
3. Enter your desired URL limit (e.g., 50 for quick audits or 500 for comprehensive institutional reviews).
4. Optionally configure maximum thresholds for linked PDF documents and extraction timeouts.
5. Review the balance between crawl depth and overall URL quota before saving.
6. Click **Save Changes** to apply the updated limit for future runs.

## What happens next?

When an audit run reaches the specified URL threshold, discovery completes gracefully. Candidate URLs exceeding the limit remain queued in the database for subsequent analysis runs.

## Important notes

- Lower crawl limits yield faster audit completion times and reduce AI token consumption.
- Higher limits provide broader coverage across the six canonical criteria for large websites.
- Changing crawl limits does not delete any past audit records, reports, or project configurations.""",
        },
        "de": {
            "title": "Crawl-Limits festlegen",
            "contexts": ["urls", "projects"],
            "intents": [
                "crawl-limits verwalten",
                "maximale urls pro lauf festlegen",
                "seitenlimit konfigurieren",
                "crawler budget anpassen",
            ],
            "keywords": [
                "crawl-limits",
                "maximale urls",
                "seitenlimit",
                "crawler-budget",
                "crawl-kontingent",
                "pipeline-limits",
            ],
            "suggested_prompts": [
                "Wie viele URLs kann GEOlyse maximal in einem Durchlauf analysieren?",
                "Wie passe ich das Seitenlimit für ein Projekt-Audit an?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["crawl-depth", "project-settings"],
            "body": """## Short answer

Crawl-Limits legen fest, wie viele Webseiten und PDF-Dokumente GEOlyse während eines einzelnen Analyse-Durchlaufs maximal abrufen und auswerten darf.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und gehen Sie zum Abschnitt **Crawl-Parameter**.
2. Suchen Sie das Feld **Maximale URLs pro Lauf**.
3. Tragen Sie das gewünschte Limit ein (z. B. 50 für schnelle Tests oder 500 für umfassende Audits).
4. Definieren Sie bei Bedarf Höchstgrenzen für verknüpfte PDF-Dokumente und Netzwerk-Timeouts.
5. Stimmen Sie das Seitenlimit mit der konfigurierten Crawl-Tiefe ab, um das Audit zu optimieren.
6. Klicken Sie auf **Änderungen speichern**, um die Limits für künftige Läufe zu übernehmen.

## What happens next?

Erreicht der Lauf das definierte URL-Limit, wird die Discovery-Phase geordnet beendet. Überschüssige gefundene URLs verbleiben im Speicher für zukünftige Durchläufe.

## Important notes

- Niedrigere Limits verkürzen die Gesamtlaufzeit und sparen Rechen- sowie KI-Ressourcen.
- Höhere Limits ermöglichen eine umfassendere Bewertung nach den sechs kanonischen Kriterien auf großen Portalen.
- Das Ändern von Limits hat keinerlei löschende Wirkung auf bestehende Projektdaten oder Berichte.""",
        },
    },
    {
        "id": "crawl-depth",
        "category": "urls",
        "en": {
            "title": "Understanding Crawl Depth",
            "contexts": ["urls", "projects"],
            "intents": [
                "understand crawl depth",
                "set crawl depth level",
                "how deep does crawler go",
                "link hop distance",
            ],
            "keywords": [
                "crawl depth",
                "link hops",
                "depth level",
                "hierarchy traversal",
                "hop distance",
                "crawl scope",
            ],
            "suggested_prompts": [
                "What does crawl depth mean in GEOlyse?",
                "How does increasing crawl depth affect analysis duration?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["crawl-limits", "url-discovery"],
            "body": """## Short answer

Crawl depth specifies how many link hops away from the root URL seed the crawler is authorized to navigate during automated discovery.

## Steps

1. Open Project Settings and locate the **Crawl Parameters** section.
2. Find the **Max Crawl Depth** dropdown or numeric selector.
3. Select a depth level: Depth 0 audits only the root URL; Depth 1 audits the root and directly linked pages; Depth 2 or higher navigates deeper link hierarchies.
4. Consider your configured Maximum URLs limit when increasing depth to avoid exponential page discovery.
5. Click **Save Changes** to store your configuration.

## What happens next?

During URL discovery, the crawler tracks the shortest hop distance from the root seed for every link. Any candidate URL exceeding the depth threshold is skipped.

## Important notes

- Increasing crawl depth expands the potential candidate pool exponentially on large websites.
- Combine depth limits with include path prefixes to focus deep crawls strictly on key content directories.
- Adjusting crawl depth does not delete historical run findings or existing project records.""",
        },
        "de": {
            "title": "Crawl-Tiefe konfigurieren",
            "contexts": ["urls", "projects"],
            "intents": [
                "crawl-tiefe verstehen",
                "crawl-tiefe einstellen",
                "wie tief crawlt das system",
                "link-hop ebenen",
            ],
            "keywords": [
                "crawl-tiefe",
                "link-hops",
                "tiefenebene",
                "hierarchie-traversierung",
                "sprungdistanz",
                "crawl-umfang",
            ],
            "suggested_prompts": [
                "Was bedeutet die Crawl-Tiefe in GEOlyse?",
                "Wie beeinflusst eine höhere Crawl-Tiefe die Analysedauer?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["crawl-limits", "url-discovery"],
            "body": """## Short answer

Die Crawl-Tiefe bestimmt, wie viele Link-Ebenen (Sprünge) ausgehend von der Start-URL der Crawler bei der automatischen Erkennung maximal verfolgen darf.

## Steps

1. Rufen Sie die **Projekteinstellungen** auf und suchen Sie den Bereich **Crawl-Parameter**.
2. Finden Sie das Auswahlfeld **Maximale Crawl-Tiefe**.
3. Wählen Sie die Tiefe: Stufe 0 analysiert nur die Start-URL; Stufe 1 erfasst direkt verlinkte Seiten; Stufe 2 und höher folgt Verlinkungen tiefer in die Struktur.
4. Stimmen Sie die Tiefe mit Ihrem maximalen URL-Limit ab, um unkontrolliertes Seitenwachstum zu vermeiden.
5. Klicken Sie auf **Änderungen speichern**, um die Einstellung dauerhaft zu sichern.

## What happens next?

Bei der Linkerkennung registriert das System die minimale Distanz jeder URL zur Startseite. Links, die das festgelegte Tiefenlimit überschreiten, werden bei der Analyse ignoriert.

## Important notes

- Eine höhere Tiefe führt bei großen Portalen zu einem exponentiellen Anstieg gefundener Links.
- Die Kombination von Tiefenlimits mit Pfad-Präfixen kanalisiert tiefe Crawls gezielt auf Kerninhalte.
- Das Anpassen der Crawl-Tiefe berührt oder löscht zu keinem Zeitpunkt historische Daten oder Scores.""",
        },
    },
    {
        "id": "robots-txt",
        "category": "urls",
        "en": {
            "title": "Respecting robots.txt Rules",
            "contexts": ["urls", "projects"],
            "intents": [
                "robots txt handling",
                "how crawler obeys robots txt",
                "blocked by robots txt",
                "crawler user agent policy",
            ],
            "keywords": [
                "robots.txt",
                "disallow directives",
                "user-agent",
                "crawler etiquette",
                "blocked paths",
                "web compliance",
            ],
            "suggested_prompts": [
                "Does the GEOlyse crawler respect robots.txt rules?",
                "Why are certain pages marked as blocked by robots.txt?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["sitemaps", "blocked-or-private-url"],
            "body": """## Short answer

GEOlyse strictly adheres to robots.txt standards, honoring Disallow directives and crawl-delay instructions to respect web server policies and maintain ethical crawling practices.

## Steps

1. At the beginning of an audit run, the discovery worker requests `https://example.com/robots.txt`.
2. The crawler evaluates rules specified for the GEOlyse user-agent or the generic wildcard (`*`) user-agent.
3. Any URL path matching an active `Disallow:` directive is tagged as blocked and excluded from the extraction queue.
4. Review blocked URLs in the discovery logs under **Run Detail** or within Project Settings.
5. To allow GEOlyse to audit a blocked section, update your web server's robots.txt file to permit the crawler.

## What happens next?

Blocked pages are flagged with a blocked status in the run records and skipped during content downloading, OCR, and AI scoring, preventing compliance violations.

## Important notes

- Administrators cannot bypass valid robots.txt disallow directives within GEOlyse settings.
- Adhering to robots.txt protects target institutional servers from overload and policy breaches.
- Modifying robots.txt compliance rules on your external server will take effect on the next pipeline run.""",
        },
        "de": {
            "title": "robots.txt-Vorgaben beachten",
            "contexts": ["urls", "projects"],
            "intents": [
                "robots.txt behandlung",
                "wie crawler robots.txt beachtet",
                "durch robots.txt blockiert",
                "user-agent richtlinie",
            ],
            "keywords": [
                "robots.txt",
                "disallow regeln",
                "user-agent",
                "crawler-etikette",
                "blockierte pfade",
                "web-compliance",
            ],
            "suggested_prompts": [
                "Beachtet der GEOlyse-Crawler die Vorgaben der robots.txt?",
                "Warum werden bestimmte Seiten als durch robots.txt blockiert markiert?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["sitemaps", "blocked-or-private-url"],
            "body": """## Short answer

GEOlyse hält sich strikt an den robots.txt-Standard, beachtet Disallow-Anweisungen und Crawl-Delays, um Serverrichtlinien zu respektieren und Überlastungen zu vermeiden.

## Steps

1. Zu Beginn jedes Analyselaufs ruft der Discovery-Worker die Datei `https://example.com/robots.txt` des Zielservers ab.
2. Das System interpretiert die Regeln für den GEOlyse-User-Agent sowie für den allgemeinen Wildcard-Agenten (`*`).
3. Pfade, die einer aktiven `Disallow:`-Regel unterliegen, werden markiert und von der Textextraktion ausgeschlossen.
4. Kontrollieren Sie blockierte URLs in den Ausführungsprotokollen unter **Laufdetails** oder in den Einstellungen.
5. Um blockierte Abschnitte freizugeben, passen Sie die robots.txt-Datei auf Ihrem externen Webserver entsprechend an.

## What happens next?

Blockierte Seiten erhalten einen entsprechenden Sperrvermerk und werden beim Herunterladen von HTML, bei der Textextraktion, OCR und beim KI-Scoring übersprungen.

## Important notes

- Administratoren können Disallow-Vorgaben in den GEOlyse-Einstellungen nicht manuell außer Kraft setzen.
- Die Einhaltung der robots.txt garantiert rechtssichere und schonende Crawl-Prozesse auf institutionellen Servern.
- Änderungen an der externen robots.txt-Datei greifen automatisch beim nächsten Durchlauf der Analyse-Pipeline.""",
        },
    },
    {
        "id": "sitemaps",
        "category": "urls",
        "en": {
            "title": "XML Sitemap Processing",
            "contexts": ["urls", "projects"],
            "intents": [
                "xml sitemap discovery",
                "how sitemaps are used",
                "configure sitemap url",
                "sitemap index parsing",
            ],
            "keywords": [
                "sitemap",
                "xml sitemap",
                "sitemap index",
                "canonical urls",
                "discovery seed",
                "crawl scope",
            ],
            "suggested_prompts": [
                "How does GEOlyse use XML sitemaps to discover pages?",
                "Can I configure a custom sitemap URL in project settings?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["robots-txt", "url-discovery"],
            "body": """## Short answer

GEOlyse automatically detects and parses XML sitemaps referenced in robots.txt or standard root locations, rapidly seeding the discovery queue with canonical website URLs.

## Steps

1. Open Project Settings and navigate to the **Crawl Scope** or **Sitemaps** section.
2. By default, GEOlyse checks standard paths such as `/sitemap.xml` and references declared in `robots.txt`.
3. If your sitemap resides at a custom endpoint, enter the full sitemap address in the **Custom Sitemap URL** field.
4. Click **Save Changes** to update your sitemap configuration.
5. Trigger an analysis run to initiate automated sitemap parsing.

## What happens next?

The discovery worker downloads the sitemap or sitemap index, validates all listed URL entries against allowed hostnames, and populates the candidate extraction queue.

## Important notes

- Sitemaps containing thousands of URLs remain strictly bounded by your project's Maximum URLs limit.
- Entries in sitemaps are still filtered by your configured path inclusion and exclusion prefix rules.
- Sitemap discovery ensures that deep pages lacking prominent header links are identified and audited.""",
        },
        "de": {
            "title": "XML-Sitemaps verarbeiten",
            "contexts": ["urls", "projects"],
            "intents": [
                "xml sitemap erkennung",
                "wie sitemaps genutzt werden",
                "sitemap url konfigurieren",
                "sitemap index parsen",
            ],
            "keywords": [
                "sitemap",
                "xml-sitemap",
                "sitemap-index",
                "kanonische urls",
                "discovery-seed",
                "crawl-umfang",
            ],
            "suggested_prompts": [
                "Wie nutzt GEOlyse XML-Sitemaps zur Seitenerkennung?",
                "Kann ich eine benutzerdefinierte Sitemap-URL in den Einstellungen hinterlegen?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["robots-txt", "url-discovery"],
            "body": """## Short answer

GEOlyse erkennt und verarbeitet XML-Sitemaps aus der robots.txt oder Standardpfaden automatisch, um die Erkennungswarteschlange schnell mit kanonischen URLs zu befüllen.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und wechseln Sie zum Bereich **Crawl-Umfang**.
2. Standardmäßig prüft GEOlyse Standardpfade wie `/sitemap.xml` sowie Verweise in der `robots.txt`.
3. Liegt Ihre Sitemap an einem alternativen Ort, tragen Sie die Adresse in das Feld **Benutzerdefinierte Sitemap-URL** ein.
4. Prüfen Sie die URL auf Erreichbarkeit und Tippfehler, bevor Sie den Vorgang abschließen.
5. Klicken Sie auf **Änderungen speichern**, um die Einstellung zu übernehmen.
6. Starten Sie einen Analyselauf, um das Parsen der Sitemap auszulösen.

## What happens next?

Der Worker lädt die Sitemap oder den Sitemap-Index herunter, prüft alle Einträge auf erlaubte Hostnamen und speist gültige Adressen in die Analyse-Pipeline ein.

## Important notes

- Sitemaps mit tausenden URLs werden durch das im Projekt konfigurierte maximale URL-Limit begrenzt.
- Auch URLs aus Sitemaps durchlaufen Ihre definierten Pfadausschluss- und Einschlussregeln.
- Die Sitemap-Verarbeitung stellt sicher, dass auch tief verschachtelte Seiten ohne prominente Menü-Links auditiert werden.""",
        },
    },
    {
        "id": "url-discovery",
        "category": "urls",
        "en": {
            "title": "Automated URL Discovery",
            "contexts": ["urls", "analysis"],
            "intents": [
                "automated url discovery",
                "how link discovery works",
                "internal link extraction",
                "discovery pipeline stage",
            ],
            "keywords": [
                "url discovery",
                "link extraction",
                "discovery stage",
                "internal links",
                "crawler traversal",
                "seed urls",
            ],
            "suggested_prompts": [
                "How does GEOlyse discover new pages across my website?",
                "What happens during the URL discovery stage of an analysis?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["crawl-depth", "sitemaps"],
            "body": """## Short answer

Automated URL discovery identifies target pages by combining XML sitemaps, manually specified URLs, and recursive HTML hyperlink extraction up to your configured crawl depth.

## Steps

1. The discovery stage begins using the project root URL, sitemaps, and manual URLs as starting seeds.
2. As seed pages are downloaded, internal hyperlinks (`<a href="...">`) are parsed and normalized.
3. Extracted URLs are validated against allowed hostnames, robots.txt, and path prefix rules.
4. Valid URLs within depth limits are appended to the pending extraction queue.
5. Discovery concludes when reachable paths have been cataloged or the Maximum URLs cap is reached.

## What happens next?

Discovered URLs advance into the content extraction and PDF processing stages, where raw HTML and document text are ingested for AI evaluation across the six canonical criteria.

## Important notes

- Orphan pages not linked in navigation menus and omitted from sitemaps will not be discovered automatically; add them manually in Project Settings.
- Discovery logs can be inspected under Run Detail to identify any skipped or invalid links.
- Discovery never modifies or deletes project configurations or prior audit data.""",
        },
        "de": {
            "title": "Automatische Link- und URL-Erkennung",
            "contexts": ["urls", "analysis"],
            "intents": [
                "automatische url erkennung",
                "wie link discovery funktioniert",
                "interne links extrahieren",
                "discovery pipeline phase",
            ],
            "keywords": [
                "url-erkennung",
                "link-extraktion",
                "discovery-phase",
                "interne links",
                "crawler-traversierung",
                "seed-urls",
            ],
            "suggested_prompts": [
                "Wie findet GEOlyse neue Seiten auf meiner Website?",
                "Was passiert während der URL-Erkennungsphase einer Analyse?",
            ],
            "actions": ["open_project_settings", "open_project_overview"],
            "related_articles": ["crawl-depth", "sitemaps"],
            "body": """## Short answer

Die automatische URL-Erkennung kombiniert XML-Sitemaps, manuelle URLs und das rekursive Auslesen interner HTML-Hyperlinks bis zur konfigurierten Crawl-Tiefe.

## Steps

1. Die Discovery-Phase startet mit der Start-URL, Sitemaps und manuell hinterlegten URLs als Seeds.
2. Beim Abrufen der Seed-Seiten werden interne Hyperlinks (`<a href="...">`) im HTML-Quelltext extrahiert und normalisiert.
3. Jeder gefundene Link wird mit erlaubten Hostnamen, der robots.txt und hinterlegten Pfadregeln abgeglichen.
4. Gültige URLs innerhalb des Tiefenlimits werden in die Warteschlange für die Extraktion aufgenommen.
5. Die Erkennung endet geordnet, wenn alle Pfade erfasst sind oder das maximale URL-Limit erreicht ist.

## What happens next?

Erkannte URLs wechseln in die Phasen der Inhaltsextraktion und PDF-Verarbeitung, wo Texte für die Bewertung anhand der sechs kanonischen Kriterien aufbereitet werden.

## Important notes

- Verwaiste Seiten ohne interne Verlinkung und ohne Eintrag in der Sitemap müssen manuell in den Einstellungen ergänzt werden.
- Detaillierte Discovery-Logs können in den Laufdetails zur genauen Fehlersuche eingesehen werden.
- Die Erkennung verändert oder löscht zu keinem Zeitpunkt bestehende Projektdaten oder Berichte.""",
        },
    },
    {
        "id": "unsupported-url",
        "category": "urls",
        "en": {
            "title": "Handling Unsupported URLs",
            "contexts": ["urls", "projects"],
            "intents": [
                "unsupported url schemes",
                "invalid url types in crawl",
                "why was url skipped",
                "non web protocol handling",
            ],
            "keywords": [
                "unsupported url",
                "protocol schemes",
                "mailto",
                "tel",
                "javascript links",
                "skipped urls",
            ],
            "suggested_prompts": [
                "Why does GEOlyse ignore mailto: and tel: links?",
                "What URL formats are unsupported by the crawler?",
            ],
            "actions": ["open_create_project", "open_project_settings"],
            "related_articles": ["url-validation", "blocked-or-private-url"],
            "body": """## Short answer

GEOlyse audits public HTTP and HTTPS web pages and PDF documents; non-web protocol schemes, client scripts, and unsupported media files are skipped during crawling.

## Steps

1. Inspect the discovery logs under **Run Detail** or review the URL Scope table in Project Settings.
2. Identify links tagged as unsupported, such as `mailto:`, `tel:`, or `javascript:void(0)`.
3. Check for unsupported binary media files such as video streams (`.mp4`), zip archives, or executable binaries.
4. Ensure critical content is published as accessible HTML pages or readable PDF files.
5. Re-run your analysis once link structures and file formats are verified.

## What happens next?

Unsupported protocols and binary files are filtered out during link normalization and do not consume crawl quota or AI evaluation tokens.

## Important notes

- Contact links like `mailto:` and phone numbers are still parsed as text signals for Authority and Citation criteria evaluations, though not crawled as pages.
- Anchor links pointing to internal page fragments (e.g., `#contact`) are normalized to their base URL.
- Unsupported URLs never trigger pipeline run failures; they are safely bypassed.""",
        },
        "de": {
            "title": "Nicht unterstützte URL-Typen",
            "contexts": ["urls", "projects"],
            "intents": [
                "nicht unterstützte url-schemata",
                "ungültige url-typen im crawl",
                "warum wurde url übersprungen",
                "behandlung nicht-web-protokolle",
            ],
            "keywords": [
                "nicht unterstützte url",
                "protokoll-schemata",
                "mailto",
                "tel",
                "javascript-links",
                "übersprungene urls",
            ],
            "suggested_prompts": [
                "Warum ignoriert GEOlyse mailto:- und tel:-Links?",
                "Welche URL-Formate werden vom Crawler nicht unterstützt?",
            ],
            "actions": ["open_create_project", "open_project_settings"],
            "related_articles": ["url-validation", "blocked-or-private-url"],
            "body": """## Short answer

GEOlyse analysiert öffentliche HTTP- und HTTPS-Webseiten sowie PDF-Dokumente; Protokolle wie mailto, Skripte oder nicht-textuelle Binärdateien werden beim Crawl übersprungen.

## Steps

1. Prüfen Sie die Discovery-Logs in den **Laufdetails** oder den URL-Umfang in den Einstellungen.
2. Identifizieren Sie nicht unterstützte Links wie `mailto:`, `tel:` oder `javascript:void(0)`.
3. Prüfen Sie, ob Medienformate wie Videostreams (`.mp4`), ZIP-Archive oder Installationsdateien verlinkt sind.
4. Stellen Sie sicher, dass wesentliche Inhalte als lesbarer HTML-Text oder barrierefreie PDF-Dokumente bereitstehen.
5. Entfernen oder korrigieren Sie fehlerhafte Linkformate auf Ihrem Webserver.
6. Starten Sie die Analyse nach Überprüfung der Linkstruktur erneut.

## What happens next?

Nicht unterstützte Protokolle und Mediendateien werden bei der Linknormalisierung verworfen und verbrauchen weder Seitenkontingente noch KI-Rechenzeit.

## Important notes

- Kontaktlinks wie `mailto:` werden dennoch als Textsignale für die Kriterien Authority und Citation erfasst, jedoch nicht als eigenständige Seite aufgerufen.
- Sprungmarken wie `#kontakt` werden auf die übergeordnete Basis-URL normalisiert.
- Das Vorhandensein nicht unterstützter URLs führt zu keinem Abbruch des Analyselaufs.""",
        },
    },
    {
        "id": "blocked-or-private-url",
        "category": "urls",
        "en": {
            "title": "Blocked or Private URLs",
            "contexts": ["urls", "troubleshooting"],
            "intents": [
                "blocked url troubleshooting",
                "private intranet urls",
                "firewall blocked pages",
                "http 403 401 error crawl",
            ],
            "keywords": [
                "blocked url",
                "private url",
                "intranet",
                "firewall",
                "http 403",
                "http 401",
            ],
            "suggested_prompts": [
                "Why cannot GEOlyse crawl my intranet or staging site?",
                "How does the crawler handle password-protected pages?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["robots-txt", "unsupported-url"],
            "body": """## Short answer

GEOlyse audits publicly accessible web content; pages protected by login forms, HTTP authentication, CAPTCHAs, or internal intranet firewalls cannot be fetched by the crawler.

## Steps

1. Inspect the analysis logs under **Run Detail** for HTTP 401 (Unauthorized) or 403 (Forbidden) error status codes.
2. Verify whether the target URL requires an active user session, VPN connection, or SSO authentication.
3. If auditing staging environments, ensure the staging server allows public inbound requests or whitelists crawler IP addresses.
4. Remove restricted URLs from your project scope or configure path exclusions for `/admin` or `/intranet` areas.
5. Save settings and launch a new analysis run on publicly available content.

## What happens next?

URLs that cannot be retrieved due to access barriers are recorded with error statuses in the run logs without terminating the rest of the crawl pipeline.

## Important notes

- GEOlyse does not store user login credentials or bypass security paywalls.
- Content must be publicly crawlable by generative AI search engines to generate meaningful GEO scores.
- Blocked URLs never delete project records or alter previously established audit findings.""",
        },
        "de": {
            "title": "Blockierte oder private URLs",
            "contexts": ["urls", "troubleshooting"],
            "intents": [
                "blockierte url fehlerbehebung",
                "private intranet urls",
                "firewall blockierte seiten",
                "http 403 401 fehler crawl",
            ],
            "keywords": [
                "blockierte url",
                "private url",
                "intranet",
                "firewall",
                "http 403",
                "http 401",
            ],
            "suggested_prompts": [
                "Warum kann GEOlyse mein Intranet oder Staging-System nicht crawlen?",
                "Wie verhält sich der Crawler bei passwortgeschützten Seiten?",
            ],
            "actions": ["open_project_settings"],
            "related_articles": ["robots-txt", "unsupported-url"],
            "body": """## Short answer

GEOlyse auditiert öffentlich zugängliche Webseiten; Bereiche hinter Login-Masken, HTTP-Authentifizierungen, CAPTCHAs oder Intranet-Firewalls können vom Crawler nicht erfasst werden.

## Steps

1. Kontrollieren Sie die Analyse-Logs in den **Laufdetails** auf Statuscodes wie HTTP 401 (Unauthorized) oder 403 (Forbidden).
2. Prüfen Sie, ob die Ziel-URL eine aktive Benutzersitzung, VPN oder SSO-Authentifizierung voraussetzt.
3. Stellen Sie bei Staging-Umgebungen sicher, dass öffentliche Anfragen oder die IP des Crawlers serverseitig freigeschaltet sind.
4. Entfernen Sie geschützte URLs aus dem Projektumfang oder richten Sie Pfadausschlüsse für `/admin` oder `/intranet` ein.
5. Speichern Sie die Einstellungen und starten Sie einen neuen Lauf auf öffentlichen Bereichen.

## What happens next?

Seiten, die aufgrund von Zugriffsbeschränkungen scheitern, werden mit Fehlerstatus protokolliert, ohne den restlichen Crawl abzubrechen oder andere Seiten zu blockieren.

## Important notes

- GEOlyse speichert keine Zugangsdaten und umgeht keine Authentifizierungs- oder Bezahlschranken.
- Nur Inhalte, die auch für generative KI-Suchmaschinen öffentlich lesbar sind, liefern aussagekräftige GEO-Scores.
- Blockierte URLs löschen zu keinem Zeitpunkt bestehende Projektdaten oder frühere Analyseergebnisse.""",
        },
    },
]


def generate_all(base_dir: str = "product-help/content") -> None:
    print(f"Generating 27 topics (EN + DE = 54 files) in {base_dir}...")
    generated_count = 0

    for article in ARTICLES:
        art_id = article["id"]
        category = article["category"]

        for locale in ("en", "de"):
            locale_data = article[locale]
            metadata = {
                "id": art_id,
                "version": 1,
                "title": locale_data["title"],
                "locale": locale,
                "visibility": "authenticated",
                "contexts": locale_data["contexts"],
                "intents": locale_data["intents"],
                "keywords": locale_data["keywords"],
                "suggested_prompts": locale_data["suggested_prompts"],
                "actions": locale_data["actions"],
                "related_articles": locale_data["related_articles"],
                "last_reviewed": "2026-09-05",
            }
            body = locale_data["body"]
            make_article(category, metadata, body, base_dir=base_dir)
            generated_count += 1

    print(f"\nSuccessfully generated all {generated_count} articles.")


def validate_our_domain_files(base_dir: str = "product-help/content") -> bool:
    base_path = Path(base_dir)
    print("\nRunning comprehensive validation on generated articles...")
    all_ok = True
    counts = {"en": 0, "de": 0}
    word_counts: dict[str, list[int]] = {"en": [], "de": []}

    # Verify all expected files exist
    for article in ARTICLES:
        art_id = article["id"]
        cat = article["category"]
        for locale in ("en", "de"):
            path = base_path / locale / cat / f"{art_id}.md"
            if not path.exists():
                print(f"[FAIL] Missing file: {path}")
                all_ok = False
                continue
            counts[locale] += 1

            # Read and inspect
            raw = path.read_text(encoding="utf-8")
            if not raw.startswith("---\n"):
                print(f"[FAIL] {path}: missing frontmatter")
                all_ok = False
                continue
            parts = raw[4:].split("\n---\n", 1)
            if len(parts) != 2:
                print(f"[FAIL] {path}: unclosed frontmatter")
                all_ok = False
                continue
            meta_raw, body = parts
            import yaml
            meta_dict = yaml.safe_load(meta_raw)
            try:
                meta = HelpArticleMetadata.parse_obj(meta_dict)
            except Exception as e:
                print(f"[FAIL] {path}: metadata invalid: {e}")
                all_ok = False
                continue

            # Verify ID and locale match path
            if meta.id != art_id:
                print(f"[FAIL] {path}: id {meta.id} != {art_id}")
                all_ok = False
            if meta.locale != locale:
                print(f"[FAIL] {path}: locale {meta.locale} != {locale}")
                all_ok = False

            # Verify actions
            for act in meta.actions:
                if act not in ACTION_REGISTRY:
                    print(f"[FAIL] {path}: unknown action {act}")
                    all_ok = False

            # Verify headings
            body_clean = body.strip()
            headings = [line[3:].strip() for line in body_clean.splitlines() if line.startswith("## ")]
            if headings != REQUIRED_HEADINGS:
                print(f"[FAIL] {path}: invalid headings {headings}")
                all_ok = False

            # Verify word count
            wc = len(body_clean.split())
            word_counts[locale].append(wc)
            if not (150 <= wc <= 350):
                print(f"[FAIL] {path}: word count {wc} outside [150, 350]")
                all_ok = False

            # Check no raw route URLs in body
            for word in body_clean.split():
                if "/projects/" in word or "/{locale}/" in word:
                    print(f"[WARNING] Potential raw route/URL in {path}: {word}")

    # Check related_articles cross-references
    for article in ARTICLES:
        art_id = article["id"]
        cat = article["category"]
        for locale in ("en", "de"):
            locale_data = article[locale]
            for rel in locale_data["related_articles"]:
                # Ensure rel exists in ARTICLES
                target = next((a for a in ARTICLES if a["id"] == rel), None)
                if not target:
                    print(f"[FAIL] Related article '{rel}' not found in defined articles for locale {locale}")
                    all_ok = False
                else:
                    target_path = base_path / locale / target["category"] / f"{rel}.md"
                    if not target_path.exists():
                        print(f"[FAIL] Related article file {target_path} does not exist")
                        all_ok = False

    print(f"Validated files: EN={counts['en']} (expected 27), DE={counts['de']} (expected 27)")
    print(f"EN word count range: min={min(word_counts['en'])}, max={max(word_counts['en'])}, avg={sum(word_counts['en'])/len(word_counts['en']):.1f}")
    print(f"DE word count range: min={min(word_counts['de'])}, max={max(word_counts['de'])}, avg={sum(word_counts['de'])/len(word_counts['de']):.1f}")

    if all_ok:
        print("[SUCCESS] All 54 files generated and passed 100% of validation rules!")
    else:
        print("[FAILURE] Some validations failed.")
    return all_ok


def main() -> int:
    generate_all()
    ok = validate_our_domain_files()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
