BLOG_URL_HINTS: tuple[str, ...] = (
    # English
    "blog",
    "blogs",
    "blog-post",
    "blog-posts",
    "blogpost",
    "blogposts",
    "post",
    "posts",
    "article",
    "articles",
    "story",
    "stories",
    "insight",
    "insights",
    "editorial",
    "editorials",

    # German
    "artikel",
    "beitrag",
    "beitraege",
    "beiträge",
    "blogartikel",
    "blogbeitraege",
    "blogbeiträge",
    "story",
    "stories",
    "einblick",
    "einblicke",
)


NEWS_URL_HINTS: tuple[str, ...] = (
    # English
    "news",
    "latest",
    "updates",
    "update",
    "announcement",
    "announcements",
    "press",
    "press-release",
    "press-releases",
    "media",
    "newsroom",
    "bulletin",
    "bulletins",

    # German
    "aktuelles",
    "aktuell",
    "neuigkeiten",
    "neuigkeit",
    "nachrichten",
    "meldung",
    "meldungen",
    "presse",
    "pressebereich",
    "presseportal",
    "pressemitteilung",
    "pressemitteilungen",
    "medien",
    "newsroom",
)


GUIDE_URL_HINTS: tuple[str, ...] = (
    # English
    "guide",
    "guides",
    "how-to",
    "howto",
    "tutorial",
    "tutorials",
    "resource",
    "resources",
    "academy",
    "learn",
    "learning",
    "knowledge",
    "knowledge-base",
    "knowledgebase",
    "help-center",
    "help-centre",
    "manual",
    "manuals",
    "documentation",
    "docs",
    "magazine",
    "whitepaper",
    "whitepapers",
    "case-study",
    "case-studies",

    # German
    "ratgeber",
    "wissen",
    "wissenswertes",
    "leitfaden",
    "leitfaeden",
    "leitfäden",
    "anleitung",
    "anleitungen",
    "hilfe-center",
    "hilfecenter",
    "handbuch",
    "handbuecher",
    "handbücher",
    "dokumentation",
    "magazin",
    "whitepaper",
    "fallstudie",
    "fallstudien",
)


SERVICE_URL_HINTS: tuple[str, ...] = (
    # English
    "service",
    "services",
    "solution",
    "solutions",
    "offering",
    "offerings",
    "what-we-do",
    "features",
    "feature",
    "capabilities",
    "consulting",
    "advisory",
    "implementation",
    "support",
    "managed-services",
    "industries",
    "industry",
    "use-case",
    "use-cases",

    # German
    "leistung",
    "leistungen",
    "service",
    "services",
    "angebot",
    "angebote",
    "loesung",
    "loesungen",
    "lösung",
    "lösungen",
    "was-wir-tun",
    "funktionen",
    "funktion",
    "beratung",
    "consulting",
    "umsetzung",
    "implementierung",
    "support",
    "branchen",
    "branche",
    "anwendungsfall",
    "anwendungsfaelle",
    "anwendungsfälle",
)


PRODUCT_URL_HINTS: tuple[str, ...] = (
    # English
    "product",
    "products",
    "shop",
    "store",
    "catalog",
    "catalogue",
    "collection",
    "collections",
    "item",
    "items",
    "pricing",
    "price",
    "plans",
    "plan",
    "subscription",
    "subscriptions",

    # German
    "produkt",
    "produkte",
    "shop",
    "store",
    "katalog",
    "kollektion",
    "kollektionen",
    "artikel",
    "preise",
    "preis",
    "tarife",
    "tarif",
    "abo",
    "abonnement",
    "abonnements",
)


LOCATION_URL_HINTS: tuple[str, ...] = (
    # English
    "location",
    "locations",
    "site",
    "sites",
    "branch",
    "branches",
    "office",
    "offices",
    "store",
    "stores",
    "address",
    "directions",
    "map",
    "near-me",
    "local",
    "area",
    "areas",
    "region",
    "regions",

    # German
    "standort",
    "standorte",
    "filiale",
    "filialen",
    "niederlassung",
    "niederlassungen",
    "buero",
    "bueros",
    "büro",
    "büros",
    "geschaeftsstelle",
    "geschäftsstelle",
    "geschaeftsstellen",
    "geschäftsstellen",
    "adresse",
    "anfahrt",
    "karte",
    "vor-ort",
    "region",
    "regionen",
)


CONTACT_URL_HINTS: tuple[str, ...] = (
    # English
    "contact",
    "contact-us",
    "get-in-touch",
    "reach-us",
    "support",
    "customer-service",
    "customer-support",
    "helpdesk",
    "hotline",
    "enquiry",
    "inquiry",

    # German
    "kontakt",
    "kontaktieren",
    "kontaktformular",
    "support",
    "kundenservice",
    "kundendienst",
    "hilfe",
    "hotline",
    "anfrage",
)


ABOUT_URL_HINTS: tuple[str, ...] = (
    # English
    "about",
    "about-us",
    "company",
    "who-we-are",
    "our-story",
    "mission",
    "vision",
    "values",
    "team",
    "people",
    "leadership",
    "management",
    "history",

    # German
    "ueber-uns",
    "über-uns",
    "unternehmen",
    "firma",
    "wer-wir-sind",
    "geschichte",
    "mission",
    "vision",
    "werte",
    "team",
    "personen",
    "leitung",
    "management",
)


FAQ_URL_HINTS: tuple[str, ...] = (
    # English
    "faq",
    "faqs",
    "questions",
    "answers",
    "q-and-a",
    "qna",
    "help",
    "support",

    # German
    "faq",
    "haeufige-fragen",
    "häufige-fragen",
    "fragen",
    "antworten",
    "hilfe",
    "support",
)


LEGAL_URL_HINTS: tuple[str, ...] = (
    # English
    "legal",
    "privacy",
    "privacy-policy",
    "terms",
    "terms-of-service",
    "terms-and-conditions",
    "conditions",
    "cookies",
    "cookie-policy",
    "disclaimer",
    "accessibility",
    "compliance",

    # German
    "impressum",
    "datenschutz",
    "datenschutzerklaerung",
    "datenschutzerklärung",
    "agb",
    "nutzungsbedingungen",
    "bedingungen",
    "cookie",
    "cookies",
    "cookie-richtlinie",
    "haftungsausschluss",
    "barrierefreiheit",
    "compliance",
)


CAREER_URL_HINTS: tuple[str, ...] = (
    # English
    "career",
    "careers",
    "jobs",
    "job",
    "vacancies",
    "vacancy",
    "positions",
    "position",
    "hiring",
    "join-us",
    "work-with-us",
    "recruiting",

    # German
    "karriere",
    "jobs",
    "job",
    "stellenangebote",
    "stelle",
    "stellen",
    "offene-stellen",
    "bewerbung",
    "bewerben",
    "ausbildung",
    "praktikum",
    "recruiting",
)


PROFILE_URL_HINTS: tuple[str, ...] = (
    # English
    "profile",
    "profiles",
    "person",
    "people",
    "author",
    "authors",
    "team",
    "staff",
    "member",
    "members",
    "employee",
    "employees",
    "speaker",
    "speakers",
    "coach",
    "coaches",
    "expert",
    "experts",

    # German
    "profil",
    "profile",
    "person",
    "personen",
    "autor",
    "autoren",
    "team",
    "mitarbeiter",
    "mitarbeiterinnen",
    "mitglied",
    "mitglieder",
    "sprecher",
    "sprecherinnen",
    "coach",
    "coaches",
    "experte",
    "experten",
)


EVENT_URL_HINTS: tuple[str, ...] = (
    # English
    "event",
    "events",
    "calendar",
    "webinar",
    "webinars",
    "seminar",
    "seminars",
    "workshop",
    "workshops",
    "conference",
    "conferences",
    "meeting",
    "meetings",
    "training",
    "trainings",

    # German
    "veranstaltung",
    "veranstaltungen",
    "termin",
    "termine",
    "kalender",
    "webinar",
    "webinare",
    "seminar",
    "seminare",
    "workshop",
    "workshops",
    "konferenz",
    "konferenzen",
    "tagung",
    "tagungen",
    "schulung",
    "schulungen",
)


PROGRAM_URL_HINTS: tuple[str, ...] = (
    # English
    "program",
    "programs",
    "programme",
    "programmes",
    "course",
    "courses",
    "study",
    "studies",
    "degree",
    "degrees",
    "bachelor",
    "master",
    "phd",
    "doctorate",
    "education",
    "training",
    "curriculum",

    # German
    "programm",
    "programme",
    "kurs",
    "kurse",
    "studium",
    "studieren",
    "studiengang",
    "studiengaenge",
    "studiengänge",
    "abschluss",
    "abschlussziel",
    "bachelor",
    "master",
    "promotion",
    "doktorat",
    "bildung",
    "weiterbildung",
    "lehre",
)


DOCUMENT_URL_HINTS: tuple[str, ...] = (
    # English
    "document",
    "documents",
    "download",
    "downloads",
    "file",
    "files",
    "pdf",
    "form",
    "forms",
    "brochure",
    "brochures",
    "flyer",
    "guideline",
    "guidelines",
    "policy",
    "policies",
    "report",
    "reports",

    # German
    "dokument",
    "dokumente",
    "download",
    "downloads",
    "datei",
    "dateien",
    "pdf",
    "formular",
    "formulare",
    "broschuere",
    "broschüre",
    "broschueren",
    "broschüren",
    "flyer",
    "richtlinie",
    "richtlinien",
    "ordnung",
    "ordnungen",
    "bericht",
    "berichte",
)


LISTING_URL_HINTS: tuple[str, ...] = (
    # English
    "category",
    "categories",
    "tag",
    "tags",
    "archive",
    "archives",
    "author",
    "authors",
    "page",
    "pages",
    "index",
    "list",
    "listing",
    "overview",
    "all",

    # German
    "kategorie",
    "kategorien",
    "schlagwort",
    "schlagworte",
    "archiv",
    "archive",
    "autor",
    "autoren",
    "seite",
    "seiten",
    "index",
    "liste",
    "uebersicht",
    "übersicht",
    "alle",
)


SEARCH_URL_HINTS: tuple[str, ...] = (
    # English
    "search",
    "find",
    "results",
    "query",

    # German
    "suche",
    "suchen",
    "suchergebnisse",
    "ergebnisse",
)


AUTH_URL_HINTS: tuple[str, ...] = (
    # English
    "login",
    "logout",
    "signin",
    "sign-in",
    "signup",
    "sign-up",
    "register",
    "registration",
    "account",
    "profile-settings",
    "password",
    "reset-password",

    # German
    "anmelden",
    "abmelden",
    "einloggen",
    "registrieren",
    "registrierung",
    "konto",
    "passwort",
    "passwort-zuruecksetzen",
    "passwort-zurücksetzen",
)


CHECKOUT_URL_HINTS: tuple[str, ...] = (
    # English
    "cart",
    "basket",
    "checkout",
    "order",
    "orders",
    "payment",
    "shipping",
    "billing",

    # German
    "warenkorb",
    "kasse",
    "bestellung",
    "bestellungen",
    "zahlung",
    "versand",
    "rechnung",
)


TECHNICAL_URL_HINTS: tuple[str, ...] = (
    "api",
    "assets",
    "asset",
    "static",
    "media",
    "images",
    "image",
    "img",
    "css",
    "js",
    "javascript",
    "fonts",
    "font",
    "xml",
    "json",
    "feed",
    "rss",
    "sitemap",
    "print",
)


NEGATIVE_CONTENT_URL_HINTS: tuple[str, ...] = (
    *AUTH_URL_HINTS,
    *CHECKOUT_URL_HINTS,
    *TECHNICAL_URL_HINTS,
)


NEGATIVE_ARTICLE_URL_HINTS: tuple[str, ...] = (
    *AUTH_URL_HINTS,
    *CHECKOUT_URL_HINTS,
    *TECHNICAL_URL_HINTS,
    *LISTING_URL_HINTS,
    *SEARCH_URL_HINTS,
)