export type GuideCategory =
  | "getting_started"
  | "projects_crawling"
  | "pipelines"
  | "research_inventory"
  | "scoring_insights"
  | "recommendations"
  | "reports_benchmarks"
  | "account_settings";

export interface GuideStep {
  step: number;
  title: string;
  description: string;
}

export interface GuideSection {
  id: string;
  category: GuideCategory;
  title: string;
  summary: string;
  iconName: "Compass" | "FolderKanban" | "Workflow" | "FileSearch" | "TrendingUp" | "Wrench" | "Scale" | "Settings";
  steps?: GuideStep[];
  callout?: {
    type: "info" | "tip" | "warning";
    title?: string;
    text: string;
  };
  deepLink?: {
    label: string;
    href: string;
  };
}

export interface FaqItem {
  id: string;
  category: GuideCategory;
  question: string;
  answer: string;
  relatedGuideSectionId?: string;
}

export interface HelpData {
  categories: Record<GuideCategory, string>;
  guideSections: GuideSection[];
  faqs: FaqItem[];
}

export const deHelpData: HelpData = {
  categories: {
    getting_started: "Erste Schritte",
    projects_crawling: "Projekte & Crawling",
    pipelines: "Pipeline & Ausführung",
    research_inventory: "Recherche & Inventar",
    scoring_insights: "GEO-Score & Analysen",
    recommendations: "Aufgaben & Empfehlungen",
    reports_benchmarks: "Berichte & Benchmarks",
    account_settings: "Konto & Einstellungen",
  },
  guideSections: [
    {
      id: "getting-started",
      category: "getting_started",
      title: "1. Erste Schritte mit GeoLyse",
      summary:
        "GeoLyse ist eine spezialisierte Plattform zur Optimierung der Auffindbarkeit und Zitierfähigkeit von Hochschul-Websites in generativen KI-Suchmaschinen (Generative Engine Optimization, GEO). Es analysiert automatisch Ihre Webseiten und Dokumente und leitet konkrete Handlungsempfehlungen ab.",
      iconName: "Compass",
      steps: [
        {
          step: 1,
          title: "Projekt anlegen",
          description: "Erstellen Sie ein neues Projekt mit Ihrer Hochschul-URL und optionalen Pfadfiltern.",
        },
        {
          step: 2,
          title: "Analyse-Pipeline starten",
          description: "Starten Sie den Crawl- und Auswertungsprozess, der URLs indexiert, PDFs extrahiert und LLM-Bewertungen durchführt.",
        },
        {
          step: 3,
          title: "Ergebnisse & Empfehlungen prüfen",
          description: "Untersuchen Sie den ermittelten GEO-Score, das Seiteninventar und priorisierte Empfehlungen zur Optimierung.",
        },
      ],
      callout: {
        type: "info",
        title: "Was ist GEO?",
        text: "GEO steht für Generative Engine Optimization. Während klassisches SEO auf Suchmaschinen-Rankings zielt, optimiert GEO Inhalte dafür, von KI-Modellen wie ChatGPT, Claude oder Perplexity korrekt verstanden, zusammengefasst und als zitierte Quelle herangezogen zu werden.",
      },
      deepLink: {
        label: "Neues Projekt anlegen",
        href: "/projects/new",
      },
    },
    {
      id: "projects-crawling",
      category: "projects_crawling",
      title: "2. Projekte & Crawl-Konfiguration",
      summary:
        "Jedes Projekt repräsentiert eine zu analysierende Institution oder Fakultäts-Website. Sie können genaue Grenzen für den Crawler definieren, um gezielt relevante Bereiche zu untersuchen und unnötigen Datenverkehr zu vermeiden.",
      iconName: "FolderKanban",
      steps: [
        {
          step: 1,
          title: "Basis-Daten festlegen",
          description: "Geben Sie Projektname, Website-URL und optional eine XML-Sitemap-URL für schnelle URL-Entdeckung an.",
        },
        {
          step: 2,
          title: "Erlaubte Hosts & Pfad-Präfixe",
          description: "Definieren Sie Erlaubte Hosts (z.B. thws.de) sowie Pfadeinschlüsse (z.B. /de/fakultaeten/) und Pfadausschlüsse (z.B. /presse/, /archiv/, /impressum/).",
        },
        {
          step: 3,
          title: "Crawl-Grenzen einstellen",
          description: "Passen Sie Max. URLs (Standard 200), Max. Tiefe (Standard 4), Robots.txt-Beachtung und Max. PDFs pro Seite an.",
        },
      ],
      callout: {
        type: "tip",
        title: "Projektstatus",
        text: "Projekte können die Status 'Aktiv' (voll funktionsfähig und scannbar), 'Inaktiv' (pausiert) oder 'Archiviert' (in Übersichten ausgeblendet, aber Historie bleibt erhalten) besitzen.",
      },
      deepLink: {
        label: "Zu den Projekten",
        href: "/projects",
      },
    },
    {
      id: "pipelines",
      category: "pipelines",
      title: "3. Pipeline-Ausführung & Statusverfolgung",
      summary:
        "Analysen laufen im Hintergrund über asynchrone Prefect-Pipelines. Sie können den aktuellen Fortschritt in Echtzeit verfolgen, Zwischenergebnisse einsehen oder fehlerhafte Läufe wiederholen.",
      iconName: "Workflow",
      steps: [
        {
          step: 1,
          title: "Pipeline starten",
          description: "Starten Sie eine Analyse direkt beim Anlegen oder über den Button 'Analyse starten' in der Projektübersicht.",
        },
        {
          step: 2,
          title: "Phasen beobachten",
          description: "Die Pipeline durchläuft sequentiell Phasen: Crawling & Link-Discovery, PDF-Download & OCR-Extraktion, LLM-Inhaltsevaluation sowie Score-Aggregation.",
        },
        {
          step: 3,
          title: "Steuerung & Wiederholung",
          description: "Laufende Analysen können abgebrochen werden. Fehlgeschlagene Läufe können nach Ablauf einer kurzen Abkühlzeit erneut versucht werden.",
        },
      ],
      callout: {
        type: "warning",
        title: "Pipeline-Status",
        text: "Ein Lauf kann den Zustand PENDING_SUBMISSION, QUEUED, RUNNING, SUCCEEDED, FAILED oder CANCELLED annehmen. Terminale Zustände wie SUCCEEDED oder FAILED verbleiben unveränderlich.",
      },
    },
    {
      id: "research-inventory",
      category: "research_inventory",
      title: "4. Recherche & Inventar (Seiten & PDFs)",
      summary:
        "Im Recherchebereich erhalten Sie eine detaillierte Aufstellung aller erfassten HTML-Seiten und verknüpften PDF-Dokumente inklusive Crawl-Status, Qualitätsindikatoren und manuellem URL-Management.",
      iconName: "FileSearch",
      steps: [
        {
          step: 1,
          title: "Seiten-Inventar filtern",
          description: "Durchsuchen Sie alle erfassten URLs, filtern Sie nach Status und sortieren Sie nach Score oder letztem Crawl-Datum.",
        },
        {
          step: 2,
          title: "PDF-Bibliothek analysieren",
          description: "Prüfen Sie heruntergeladene PDFs auf Erkennbarkeit, Textextraktion und OCR-Bedarf.",
        },
        {
          step: 3,
          title: "URLs gezielt hinzufügen",
          description: "Fügen Sie über 'URL hinzufügen' neue Links entweder zur allgemeinen Warteschlange ('In Warteschlange') oder zur Sofortanalyse ('Jetzt analysieren') hinzu.",
        },
      ],
    },
    {
      id: "scoring-insights",
      category: "scoring_insights",
      title: "5. GEO-Score & Auswertungsdetails",
      summary:
        "GeoLyse berechnet einen Gesamt-GEO-Score (0 bis 100 Punkte) sowie Sterne-Bewertungen auf Basis wissenschaftlich evaluierter Kriterien wie Inhaltsklarheit, Studienangebots-Transparenz, Beratungsangebote und Zitationsfähigkeit.",
      iconName: "TrendingUp",
      steps: [
        {
          step: 1,
          title: "Übersicht & Score-Bänder",
          description: "Sehen Sie die Verteilung der bewerteten Seiten auf Qualitätsstufen (z.B. Exzellent, Gut, Verbesserungsbedarf).",
        },
        {
          step: 2,
          title: "Veränderungsansicht ('Changes')",
          description: "Vergleichen Sie den aktuellen Lauf mit früheren Analysen, um Score-Deltas und größte Gewinner/Verlierer unter den Seiten zu identifizieren.",
        },
        {
          step: 3,
          title: "Detailprüfung pro Seite",
          description: "Klicken Sie auf eine Seite, um angewandte Prompts, LLM-Antworten und detektierte Signale zu inspizieren.",
        },
      ],
    },
    {
      id: "recommendations",
      category: "recommendations",
      title: "6. Aufgaben & Handlungsempfehlungen",
      summary:
        "Zu jeder untersuchten Seite formuliert das System konkrete Maßnahmen, die Ihre GEO-Sichtbarkeit steigern. Aufgaben besitzen Prioritäten und können im Team verwaltet werden.",
      iconName: "Wrench",
      steps: [
        {
          step: 1,
          title: "Nach Priorität sortieren",
          description: "Nutzen Sie Schnellfilter wie 'Quick Wins' für leicht umsetzbare Maßnahmen oder 'Hohe Priorität' für kritische strukturelle Lücken.",
        },
        {
          step: 2,
          title: "Begründung & Lösungsvorschlag einsehen",
          description: "Klappen Sie die Empfehlung auf, um den genauen Grund ('Warum es wichtig ist') und Code-/Text-Vorlagen zu sehen.",
        },
        {
          step: 3,
          title: "Aufgabe bearbeiten oder Einzelseite neu analysieren",
          description: "Markieren Sie erledigte Punkte als 'Erledigt' oder verwerfen Sie irrelevante Punkte. Nach einer Änderung auf der Website können Sie mit 'Seite neu analysieren' eine gezielte Einzelauswertung anstoßen.",
        },
      ],
      callout: {
        type: "tip",
        title: "Einzelseiten-Reanalyse",
        text: "Sie müssen nach einer Textänderung nicht die gesamte Domain neu crawlen: Nutzen Sie 'Seite neu analysieren', um das Ergebnis innerhalb weniger Sekunden zu aktualisieren.",
      },
    },
    {
      id: "reports-benchmarks",
      category: "reports_benchmarks",
      title: "7. Formelle Berichte & Benchmark-Vergleiche",
      summary:
        "Teilen Sie Analyseergebnisse als formelle Berichte oder vergleichen Sie Ihre Hochschule im Benchmark-Cluster mit relevanten Mitbewerbern.",
      iconName: "Scale",
      steps: [
        {
          step: 1,
          title: "Formellen Bericht generieren",
          description: "Wählen Sie unter 'Formelle Berichte' einen abgeschlossenen Pipeline-Lauf und die gewünschte Sprache (DE/EN), um ein druckreifes Dokument zu erzeugen.",
        },
        {
          step: 2,
          title: "Benchmark-Cluster anlegen",
          description: "Erstellen Sie im Benchmark-Bereich Cluster, definieren Sie die primäre Hochschule und fügen Sie Vergleichshochschulen hinzu.",
        },
        {
          step: 3,
          title: "Radar- & Ranglisten-Vergleich",
          description: "Analysieren Sie Stärken und Schwächen im direkten Vergleich anhand von Netzdiagrammen (Radar-Charts) und Kriterien-Ranglisten.",
        },
      ],
      deepLink: {
        label: "Zu den Benchmarks",
        href: "/benchmarks",
      },
    },
    {
      id: "account-settings",
      category: "account_settings",
      title: "8. Benutzerkonto, Darstellung & Systemkonfiguration",
      summary:
        "Verwalten Sie Ihre Benutzerdaten, Sicherheitseinstellungen und die Benutzeroberfläche nach Ihren Bedürfnissen.",
      iconName: "Settings",
      steps: [
        {
          step: 1,
          title: "Profil & Passwort ändern",
          description: "Unter 'Konto' können Sie Vorname, Nachname, Benutzername und E-Mail aktualisieren sowie Ihr Passwort sicher ändern.",
        },
        {
          step: 2,
          title: "Darstellung & Sprache",
          description: "Wechseln Sie in der linken Seitenleiste mit einem Klick zwischen Hell- und Dunkelmodus sowie zwischen Deutsch (DE) und Englisch (EN).",
        },
        {
          step: 3,
          title: "Admin AI-Pipeline (für Administratoren)",
          description: "Administratoren können unter /admin/ai-pipeline Kriterien-Gewichtungen anpassen und Auswertungs-Prompts modifizieren.",
        },
      ],
      deepLink: {
        label: "Kontoeinstellungen öffnen",
        href: "/account",
      },
    },
  ],
  faqs: [
    {
      id: "faq-create-project",
      category: "projects_crawling",
      question: "Wie lege ich ein neues Projekt an?",
      answer:
        "Klicken Sie in der Seitenleiste auf 'Projekte' und anschließend auf 'Neues Projekt' (oder direkt auf das Plus-Symbol). Tragen Sie den Namen der Hochschule und die Start-URL ein. Sie können das Projekt als Entwurf speichern oder sofort die erste Analyse auslösen.",
      relatedGuideSectionId: "projects-crawling",
    },
    {
      id: "faq-allowed-hosts",
      category: "projects_crawling",
      question: "Wozu dienen 'Erlaubte Hosts' und 'Pfad-Präfixe'?",
      answer:
        "Erlaubte Hosts verhindern, dass der Crawler externen Links auf fremde Domains folgt. Robots.txt-Regeln werden standardmäßig beachtet. Pfadeinschlüsse (z.B. '/de/studium/') schränken den Crawl gezielt auf Studieninhalte ein, während Pfadausschlüsse (z.B. '/presse/', '/archiv/') irrelevante News-Seiten aussparen, um das Crawl-Budget optimal zu nutzen.",
      relatedGuideSectionId: "projects-crawling",
    },
    {
      id: "faq-project-status",
      category: "projects_crawling",
      question: "Was bedeuten die Projektstatus Aktiv, Inaktiv und Archiviert?",
      answer:
        "Aktive Projekte können jederzeit gecrawlt werden. Inaktive Projekte sind für geplante Scans pausiert. Archivierte Projekte werden in der Standard-Auswahl ausgeblendet, damit die Projektliste übersichtlich bleibt – alle bisherigen Daten und Scores bleiben jedoch dauerhaft erhalten.",
      relatedGuideSectionId: "projects-crawling",
    },
    {
      id: "faq-pipeline-statuses",
      category: "pipelines",
      question: "Was bedeuten die verschiedenen Pipeline-Status?",
      answer:
        "QUEUED bedeutet, dass die Aufgabe in der Prefect-Warteschlange steht. RUNNING zeigt an, dass Crawling, Text-Extraktion oder LLM-Bewertungen aktiv ausgeführt werden. SUCCEEDED signalisiert erfolgreichen Abschluss. FAILED bedeutet, dass ein unvorhergesehener Fehler aufgetreten ist. CANCELLED bedeutet, dass der Lauf manuell abgebrochen wurde.",
      relatedGuideSectionId: "pipelines",
    },
    {
      id: "faq-retry-pipeline",
      category: "pipelines",
      question: "Kann ich eine fehlgeschlagene Pipeline erneut starten?",
      answer:
        "Ja. Wenn der Fehler als wiederholbar eingestuft ist, erscheint auf der Analyse-Detailseite der Button 'Analyse wiederholen'. Falls eine Abkühlzeit (Cooldown) erforderlich ist, wird die verbleibende Wartezeit angezeigt.",
      relatedGuideSectionId: "pipelines",
    },
    {
      id: "faq-cancel-pipeline",
      category: "pipelines",
      question: "Wie breche ich einen laufenden Crawl ab?",
      answer:
        "Öffnen Sie die laufende Analyse über die Projektübersicht oder den Analyse-Fortschrittsbildschirm und klicken Sie auf 'Analyse abbrechen'. Die Pipeline leitet einen geordneten Abbruch ein.",
      relatedGuideSectionId: "pipelines",
    },
    {
      id: "faq-single-url-add",
      category: "research_inventory",
      question: "Wie kann ich eine einzelne URL gezielt analysieren, ohne die ganze Website neu zu crawlen?",
      answer:
        "Gehen Sie im Projekt auf 'Recherche', klicken Sie auf 'URL hinzufügen' und wählen Sie 'Jetzt analysieren'. GeoLyse crawlt und bewertet dann sofort ausschließlich diese eine Adresse.",
      relatedGuideSectionId: "research-inventory",
    },
    {
      id: "faq-pdf-handling",
      category: "research_inventory",
      question: "Wie werden verlinkte PDF-Dokumente behandelt?",
      answer:
        "Verlinkte PDFs werden bis zum konfigurierten Limit automatisch geladen und textlich extrahiert. Bei gescannten oder komplex formatierten Dokumenten führt GeoLyse eine OCR-Prüfung durch und berechnet einen separaten PDF-Qualitätsindex.",
      relatedGuideSectionId: "research-inventory",
    },
    {
      id: "faq-geo-score-calc",
      category: "scoring_insights",
      question: "Wie setzt sich der GEO-Score zusammen?",
      answer:
        "Der Score (0-100) aggregiert standardisierte Bewertungskriterien aus der LLM-Evaluation. Er misst, wie strukturiert, verständlich, vertrauenswürdig und zitierfähig Inhalte für KI-Suchmaschinen aufbereitet sind, insbesondere im Hinblick auf Studieninteressierte und akademische Programme.",
      relatedGuideSectionId: "scoring-insights",
    },
    {
      id: "faq-compare-runs",
      category: "scoring_insights",
      question: "Wie kann ich Verbesserungen über die Zeit nachvollziehen?",
      answer:
        "Im Projekt-Dashboard können Sie zwischen der Ansicht 'Aktuell' und 'Veränderungen' umschalten. Dort sehen Sie Score-Deltas, Score-Bänder im Zeitverlauf sowie die stärksten Gewinner und Verlierer unter den Seiten.",
      relatedGuideSectionId: "scoring-insights",
    },
    {
      id: "faq-task-lifecycle",
      category: "recommendations",
      question: "Was passiert, wenn ich eine Empfehlung als 'Erledigt' oder 'Verworfen' markiere?",
      answer:
        "'Erledigt' verschiebt die Empfehlung in das Archiv gelöster Aufgaben und erhöht Ihre Erledigungsquote. 'Verwerfen' schließt die Aufgabe mit Angabe einer optionalen Begründung. Beide können jederzeit wieder geöffnet werden.",
      relatedGuideSectionId: "recommendations",
    },
    {
      id: "faq-formal-report",
      category: "reports_benchmarks",
      question: "Wie erstelle ich einen formellen Bericht für Gremien oder Dekanate?",
      answer:
        "Navigieren Sie zu 'Formelle Berichte', wählen Sie einen erfolgreichen Analyse-Lauf und die gewünschte Sprache (Deutsch oder Englisch) und klicken Sie auf 'Bericht generieren'. Der fertige Bericht kann direkt im Browser betrachtet oder heruntergeladen werden.",
      relatedGuideSectionId: "reports-benchmarks",
    },
    {
      id: "faq-benchmarks",
      category: "reports_benchmarks",
      question: "Was sind Benchmark-Cluster und wie nutze ich sie?",
      answer:
        "Benchmark-Cluster bündeln Ihre Primär-Hochschule mit mehreren Vergleichshochschulen. Nach dem Ausführen der Analysen können Sie Stärken und Schwächen im Netzdiagramm vergleichen und eine Rangliste nach Kriterien einsehen.",
      relatedGuideSectionId: "reports-benchmarks",
    },
    {
      id: "faq-theme-language",
      category: "account_settings",
      question: "Wie wechsle ich zwischen Hell-/Dunkelmodus und Deutsch/Englisch?",
      answer:
        "Am unteren Rand der linken Seitenleiste finden Sie das Sonnen-/Mond-Symbol für den Theme-Wechsel sowie die Sprachumschaltung (DE / EN). Ihre Auswahl wird dauerhaft in Cookies gespeichert.",
      relatedGuideSectionId: "account-settings",
    },
  ],
};

export const enHelpData: HelpData = {
  categories: {
    getting_started: "Getting Started",
    projects_crawling: "Projects & Crawling",
    pipelines: "Pipeline & Execution",
    research_inventory: "Research & Inventory",
    scoring_insights: "GEO Score & Insights",
    recommendations: "Tasks & Recommendations",
    reports_benchmarks: "Reports & Benchmarks",
    account_settings: "Account & Settings",
  },
  guideSections: [
    {
      id: "getting-started",
      category: "getting_started",
      title: "1. Getting Started with GeoLyse",
      summary:
        "GeoLyse is a specialized platform for evaluating and improving the visibility, authority, and citation frequency of higher education websites in generative AI search engines (Generative Engine Optimization, GEO). It crawls institutional web assets and produces actionable recommendations.",
      iconName: "Compass",
      steps: [
        {
          step: 1,
          title: "Create a Project",
          description: "Set up a project with your university's domain, target keywords, and optional path restrictions.",
        },
        {
          step: 2,
          title: "Run the Analysis Pipeline",
          description: "Trigger an automated crawl and evaluation pipeline that indexes pages, parses linked PDFs, and performs LLM-based audits.",
        },
        {
          step: 3,
          title: "Review Results & Insights",
          description: "Examine your overall GEO score, discover pages requiring action, and apply prioritized recommendations.",
        },
      ],
      callout: {
        type: "info",
        title: "What is GEO?",
        text: "GEO stands for Generative Engine Optimization. While traditional SEO optimizes for rank positions on search engine result pages, GEO optimizes institutional content to be accurately understood, summarized, and cited by AI engines like ChatGPT, Claude, and Perplexity.",
      },
      deepLink: {
        label: "Create New Project",
        href: "/projects/new",
      },
    },
    {
      id: "projects-crawling",
      category: "projects_crawling",
      title: "2. Projects & Crawl Configuration",
      summary:
        "Each project represents an institutional website or faculty subdomain. You can precisely control crawler boundaries to avoid unwanted pages and focus on key degree programs and academic content.",
      iconName: "FolderKanban",
      steps: [
        {
          step: 1,
          title: "Define Project Identity",
          description: "Enter your project name, primary website URL, and an optional XML sitemap URL for rapid page discovery.",
        },
        {
          step: 2,
          title: "Configure Allowed Hosts & Path Prefixes",
          description: "Specify allowed domain hosts and configure Include Prefixes (e.g. /en/faculties/) and Exclude Prefixes (e.g. /press/, /archive/, /imprint/).",
        },
        {
          step: 3,
          title: "Set Crawling Limits",
          description: "Configure maximum URLs (default 200), crawl depth (default 4), robots.txt respect, and maximum PDFs per page to manage scope.",
        },
      ],
      callout: {
        type: "tip",
        title: "Project Statuses",
        text: "Projects can be set to 'Active' (scannable and editable), 'Inactive' (paused), or 'Archived' (hidden from primary selectors while preserving all historical analysis data).",
      },
      deepLink: {
        label: "View Projects",
        href: "/projects",
      },
    },
    {
      id: "pipelines",
      category: "pipelines",
      title: "3. Pipeline Execution & Status Monitoring",
      summary:
        "Analyses run in the background via asynchronous Prefect 2 workflows. You can monitor execution stages in real time, view token usage, and manage cancellations or retries.",
      iconName: "Workflow",
      steps: [
        {
          step: 1,
          title: "Triggering a Run",
          description: "Start a pipeline during project creation or click 'Start Analysis' from the project dashboard.",
        },
        {
          step: 2,
          title: "Tracking Stages",
          description: "Pipelines advance through Crawling & Discovery, PDF Extraction & OCR, LLM Evaluation, and Score Aggregation.",
        },
        {
          step: 3,
          title: "Cancellation & Retry",
          description: "In-progress runs can be cancelled cleanly. Failed runs can be retried once any cooldown interval has passed.",
        },
      ],
      callout: {
        type: "warning",
        title: "Lifecycle States",
        text: "Runs transition through PENDING_SUBMISSION, QUEUED, RUNNING, and reach terminal states: SUCCEEDED, FAILED, or CANCELLED. Terminal states are persistent and never overwritten.",
      },
    },
    {
      id: "research-inventory",
      category: "research_inventory",
      title: "4. Research & Inventory (Pages & PDFs)",
      summary:
        "The Research hub provides a comprehensive catalog of discovered web pages and PDF files, along with extraction quality flags and granular URL scope controls.",
      iconName: "FileSearch",
      steps: [
        {
          step: 1,
          title: "Explore Page Records",
          description: "Search, filter by status, and sort pages by title, score, or last crawl timestamp.",
        },
        {
          step: 2,
          title: "Audit PDF Quality",
          description: "Inspect downloaded PDFs to verify text extraction completeness, OCR flags, and quality indices.",
        },
        {
          step: 3,
          title: "Manage Custom URLs",
          description: "Use 'Add URL' to queue specific URLs for the next run or trigger an immediate 'Analyze now' single-page audit.",
        },
      ],
    },
    {
      id: "scoring-insights",
      category: "scoring_insights",
      title: "5. GEO Score & Analytical Insights",
      summary:
        "GeoLyse calculates an overall 0-100 GEO Score and a star rating based on standardized evaluation criteria: clarity, program visibility, advising support, and citation authority.",
      iconName: "TrendingUp",
      steps: [
        {
          step: 1,
          title: "Overview & Score Bands",
          description: "Examine the distribution of scored pages across quality tiers (e.g. Excellent, Good, Needs Attention).",
        },
        {
          step: 2,
          title: "Changes View",
          description: "Switch to the 'Changes' tab to compare against previous runs, track net score deltas, and review page movers.",
        },
        {
          step: 3,
          title: "Page-Level Drill Down",
          description: "Inspect individual page audits to view criteria scores, rendered prompts, raw LLM responses, and detected signals.",
        },
      ],
    },
    {
      id: "recommendations",
      category: "recommendations",
      title: "6. Tasks & Actionable Recommendations",
      summary:
        "Each page audit yields concrete, prioritized recommendations to improve GEO citation rates and eliminate content gaps.",
      iconName: "Wrench",
      steps: [
        {
          step: 1,
          title: "Prioritize Tasks",
          description: "Filter recommendations by 'Quick Wins' for low-effort, high-impact fixes or 'High Priority' for critical structural issues.",
        },
        {
          step: 2,
          title: "Review Rationale & Code Solutions",
          description: "Expand any card to read 'Why it matters' and review copyable content or markup snippets.",
        },
        {
          step: 3,
          title: "Update Status & Re-Analyze",
          description: "Mark tasks as 'Done' or 'Dismiss'. Click 'Re-analyze Page' to immediately test changes on the live site.",
        },
      ],
      callout: {
        type: "tip",
        title: "Single-Page Verification",
        text: "You do not need to run a full project crawl after editing a page: use 'Re-analyze Page' to verify your improvements in seconds.",
      },
    },
    {
      id: "reports-benchmarks",
      category: "reports_benchmarks",
      title: "7. Formal Reports & Competitive Benchmarks",
      summary:
        "Generate formal executive reports or compare your university's GEO performance against peer and competitor institutions.",
      iconName: "Scale",
      steps: [
        {
          step: 1,
          title: "Generate Formal Reports",
          description: "Navigate to Formal Reports, choose a completed pipeline run and target language (DE/EN), and produce a publication-ready document.",
        },
        {
          step: 2,
          title: "Create Benchmark Clusters",
          description: "In the Benchmarks Hub, group your primary university with competitor institutions into a custom cluster or preset.",
        },
        {
          step: 3,
          title: "Compare via Radar Overlays",
          description: "Evaluate competitive strengths and weaknesses across standardized criteria using interactive radar charts and leaderboards.",
        },
      ],
      deepLink: {
        label: "Go to Benchmarks",
        href: "/benchmarks",
      },
    },
    {
      id: "account-settings",
      category: "account_settings",
      title: "8. Account, Appearance & Administration",
      summary:
        "Manage your administrator profile, security credentials, visual theme, and system configurations.",
      iconName: "Settings",
      steps: [
        {
          step: 1,
          title: "Profile & Password Management",
          description: "Update your name, username, and email, or securely change your password with validation feedback on the Account page.",
        },
        {
          step: 2,
          title: "Appearance & Language",
          description: "Toggle between Dark and Light mode, or switch between German (DE) and English (EN) at the bottom of the sidebar.",
        },
        {
          step: 3,
          title: "Admin AI Pipeline Settings",
          description: "Administrators can tune criteria weights and evaluation prompt templates at /admin/ai-pipeline.",
        },
      ],
      deepLink: {
        label: "Open Account Settings",
        href: "/account",
      },
    },
  ],
  faqs: [
    {
      id: "faq-create-project",
      category: "projects_crawling",
      question: "How do I create a new project?",
      answer:
        "Click 'Projects' in the sidebar and then '+ New Project' (or navigate directly to /projects/new). Enter your university's name and website URL. You can save it as a draft or trigger an immediate analysis crawl.",
      relatedGuideSectionId: "projects-crawling",
    },
    {
      id: "faq-allowed-hosts",
      category: "projects_crawling",
      question: "What are 'Allowed Hosts' and 'Path Prefixes'?",
      answer:
        "Allowed Hosts prevent the crawler from wandering onto external domains. By default, robots.txt directives are strictly respected. Include path prefixes (e.g. '/en/admissions/') focus the crawler on specific academic sections, while Exclude path prefixes (e.g. '/press/', '/archive/') skip non-essential pages to preserve your crawl budget.",
      relatedGuideSectionId: "projects-crawling",
    },
    {
      id: "faq-project-status",
      category: "projects_crawling",
      question: "What is the difference between Active, Inactive, and Archived projects?",
      answer:
        "Active projects can run scans and participate in scheduled crawls. Inactive projects are paused. Archived projects are hidden from default project selectors while keeping all historical data and scores intact.",
      relatedGuideSectionId: "projects-crawling",
    },
    {
      id: "faq-pipeline-statuses",
      category: "pipelines",
      question: "What do the different pipeline statuses mean?",
      answer:
        "QUEUED means the run is waiting in the Prefect job queue. RUNNING indicates crawling, text extraction, or LLM evaluation is actively executing. SUCCEEDED indicates all stages completed. FAILED means an unrecoverable error occurred. CANCELLED indicates the run was stopped by a user or timeout.",
      relatedGuideSectionId: "pipelines",
    },
    {
      id: "faq-retry-pipeline",
      category: "pipelines",
      question: "Can I retry a failed pipeline run?",
      answer:
        "Yes. If the failure is retryable, a 'Retry Run' button appears on the analysis progress page and history timeline. If a cooldown interval is required, the remaining wait time will be displayed.",
      relatedGuideSectionId: "pipelines",
    },
    {
      id: "faq-cancel-pipeline",
      category: "pipelines",
      question: "How do I cancel an in-progress pipeline run?",
      answer:
        "Open the active analysis progress page (`/projects/[id]/analysis/[runId]`) and click 'Cancel Analysis'. The pipeline will smoothly transition to CANCELLED.",
      relatedGuideSectionId: "pipelines",
    },
    {
      id: "faq-single-url-add",
      category: "research_inventory",
      question: "How can I evaluate a single URL without running a full site crawl?",
      answer:
        "In your project's Research section, click 'Add URL' and choose 'Analyze now'. GeoLyse will crawl, parse, and score only that specific URL immediately.",
      relatedGuideSectionId: "research-inventory",
    },
    {
      id: "faq-pdf-handling",
      category: "research_inventory",
      question: "How are linked PDF documents handled?",
      answer:
        "Linked PDFs are automatically discovered and downloaded up to your configured limits. Text is extracted, scanned pages undergo OCR processing, and a PDF quality score is calculated.",
      relatedGuideSectionId: "research-inventory",
    },
    {
      id: "faq-geo-score-calc",
      category: "scoring_insights",
      question: "How is the GEO Score calculated?",
      answer:
        "The 0-100 score aggregates standardized LLM evaluation criteria. It measures how effectively institutional web content provides direct, authoritative, and citable information for AI search engines.",
      relatedGuideSectionId: "scoring-insights",
    },
    {
      id: "faq-compare-runs",
      category: "scoring_insights",
      question: "How can I track score improvements over time?",
      answer:
        "Use the 'Changes' tab on the Project Dashboard or the Analysis History view to compare runs against baselines, observe score deltas, and review page movers.",
      relatedGuideSectionId: "scoring-insights",
    },
    {
      id: "faq-task-lifecycle",
      category: "recommendations",
      question: "What happens when I mark a recommendation as 'Done' or 'Dismiss'?",
      answer:
        "Marking as 'Done' moves the task into the Resolved archive and boosts your resolution rate. 'Dismiss' closes the task with an optional reason. Both can be reopened at any time.",
      relatedGuideSectionId: "recommendations",
    },
    {
      id: "faq-formal-report",
      category: "reports_benchmarks",
      question: "How do I generate a formal executive report?",
      answer:
        "Navigate to 'Formal Reports', pick a completed pipeline run and your preferred language (German or English), then click 'Generate Report'. You can preview or download it when finished.",
      relatedGuideSectionId: "reports-benchmarks",
    },
    {
      id: "faq-benchmarks",
      category: "reports_benchmarks",
      question: "What are Benchmark Clusters?",
      answer:
        "Benchmark Clusters allow you to compare your primary university against key competitor institutions across standardized criteria, visualized through comparative radar charts and leaderboards.",
      relatedGuideSectionId: "reports-benchmarks",
    },
    {
      id: "faq-theme-language",
      category: "account_settings",
      question: "How do I switch between light/dark mode and German/English?",
      answer:
        "Use the sun/moon icon at the bottom of the sidebar to toggle themes, and the language toggle (DE / EN) to switch languages. Preferences are persisted across sessions in cookies.",
      relatedGuideSectionId: "account-settings",
    },
  ],
};

export function getHelpData(locale: string): HelpData {
  return locale === "de" ? deHelpData : enHelpData;
}
