export type BlogCategoryArticle = {
  slug: string;
  title: string;
  kicker: string;
  excerpt: string;
  body: string;
  paragraphs: string[];
};

export type BlogCategory = {
  slug: string;
  title: string;
  description: string;
  overview: string;
  accent: string;
  readingTime: string;
  articles: BlogCategoryArticle[];
};

export const blogCategories: BlogCategory[] = [
  {
    slug: "essen",
    title: "Essen",
    description:
      "Kulinarische Orte, Cafes und Restaurants, die den entspannten und zugleich urbanen Charakter Wuerzburgs spiegeln.",
    overview:
      "Diese Kategorie sammelt spaeter Empfehlungen, Formate und Beobachtungen rund um Essen und Trinken in der Stadt.",
    accent: "Cafe / Restaurant / Genuss",
    readingTime: "4 Min. Lesezeit",
    articles: [
      {
        slug: "cafe-kultur",
        kicker: "Cafe Kultur",
        title: "Wo man in Wuerzburg laenger bleibt als nur fuer einen Kaffee",
        excerpt:
          "Ein guter Ort ist hier nicht nur ein Tresen, sondern ein Teil des Tagesrhythmus zwischen Studium, Arbeit und Stadtleben.",
        body:
          "Gerade in einer kompakten Stadt wie Wuerzburg sind Cafes oft Zwischenraeume: zum Ankommen, Schreiben, Warten, Lesen und Treffen. Interessant sind deshalb nicht nur Qualitaet und Karte, sondern Atmosphaere, Licht, Lage und Publikum.",
        paragraphs: [
          "Loremartige oder reale Inhalte spielen an dieser Stelle vor allem fuer die Buehne des Frontends eine Rolle. Deshalb darf ein Text auch einfach grosszuegig, weich lesbar und angenehm gesetzt sein, solange die Seite wie ein vollwertiger Blogartikel wirkt. In der Vorstellung entsteht hier ein langes Stueck ueber Cafes, in denen Studierende mit Laptops sitzen, Nachmittage langsam werden und kleine Gespraeche zwischen Espressomaschine und Fenstersitz entstehen.",
          "Wuerzburg funktioniert in dieser Erzaehlung ueber seine dichte Struktur. Ein Cafe ist nicht nur Lokal, sondern Wartezimmer, Arbeitsraum, sozialer Puffer und manchmal sogar Rueckzugsort vor dem naechsten Termin. Genau deshalb kann der Text ruhig breit werden, Atmosphaere beschreiben, Licht auf Tischen erklaeren und mit ein paar sauberen Absaetzen die Illusion eines langen Editorial Pieces schaffen.",
          "Wenn wir spaeter echte Inhalte einfuegen, kann hier problemlos konkreter gesprochen werden: ueber Bohnen, ueber Innenraeume, ueber gute Thekenplaetze oder ueber kleine Orte in Seitenstrassen, die man nur findet, wenn man Wuerzburg nicht als touristische Kulisse, sondern als benutzte Stadt liest. Fuer jetzt reicht ein plausibler, ruhiger Lesefluss, damit Layout, Typografie und Abstand sauber getestet werden koennen.",
        ],
      },
      {
        slug: "abend-restaurants",
        kicker: "Abend",
        title: "Restaurants, die eher Haltung als reine Kulisse haben",
        excerpt:
          "Ein moderner kulinarischer Guide sollte Orte zeigen, die in die Stadt passen und mehr sind als dekorative Adressen.",
        body:
          "Spannend sind Restaurants dann, wenn sie Wuerzburg nicht nur bedienen, sondern in ihrem Stil mitdenken: unkompliziert, qualitaetsbewusst, offen fuer Studierende und zugleich passend zur regionalen Kultur.",
        paragraphs: [
          "Ein langer Text ueber Abendkultur kann hier mit dem Gefuehl beginnen, dass gute Restaurants nicht nur schoen aussehen muessen, sondern eine eigene Haltung besitzen. Das heisst im Frontend vor allem: genug Textmasse, damit die Seite nach ernsthafter Publikation aussieht, mit Ueberschriften, Lesebloecken und einem Rhythmus, der auf grossen Screens ebenso gut funktioniert wie mobil.",
          "Ob Weinbar, offenes Kuechenkonzept oder kleine Karte mit regionaler Note, entscheidend ist fuer diese Demo nicht die Genauigkeit, sondern die Wirkung. Saetze duerfen gross, etwas poetisch oder sogar halb loremartig sein, solange sie die Stimmung von urbaner Abendlichkeit erzeugen. Der Benutzer soll sehen, wie Karten, Einleitungen und Folgeabschnitte aussehen, wenn spaeter echte Blogposts erscheinen.",
          "So entsteht ein glaubwuerdiger Testfall fuer die Beitragslogik: viel Text, mehrere Absaetze, saubere Weissraeume und ein Seitenaufbau, der signalisiert, dass man aus einer Kategorieansicht direkt in ein vollwertiges Lesestueck wechseln kann. Genau dieses Verhalten braucht die Oberflaeche jetzt.",
        ],
      },
      {
        slug: "wein-und-tageskueche",
        kicker: "Genuss",
        title: "Zwischen Wein und Tageskueche entsteht das lokale Profil",
        excerpt:
          "Kulinarik in Wuerzburg ist nie ganz von der Weinkultur zu trennen und genau das macht die Szene besonders.",
        body:
          "Ob schnelles Mittagessen oder laengerer Abend: Die Stadt hat dort ihre eigene Signatur, wo franenkische Bodenstaendigkeit und ein leichter urbaner Ton zusammenkommen.",
        paragraphs: [
          "Dieser Artikel darf grossflaechig erklaeren, wie Wein, Tageskueche und Stadtprofil in einer einzigen Geschichte zusammenlaufen. Selbst wenn die Details noch nicht final sind, liefert ein ausgedehnter Text die richtige visuelle Schwere. Absatz fuer Absatz kann beschrieben werden, wie Mittagsorte, kleine Menues, lokale Produkte und der Blick auf den Main zu einem editoriellen Gesamtbild verschmelzen.",
          "Fuer die Frontend-Wirkung ist es ideal, wenn nicht nur ein Einleitungssatz, sondern mehrere Textbloecke vorhanden sind. So lassen sich Zeilenlaenge, Zwischenraeume, Serif-Ueberschriften und CTA-Bloecke realistisch beurteilen. Ein kurzer Teaser reicht dafuer nicht, deshalb wird hier bewusst lang und reichlich geschrieben.",
          "Spaeter kann der Inhalt ersetzt oder praezisiert werden. Im Moment zaehlt, dass Benutzer auf einen Unterpunkt klicken und auf einer ruhigen, grosszuegigen Blogseite landen, die wie ein abgeschlossenes Magazin-Stueck funktioniert. Genau daran orientiert sich dieser Platzhaltertext.",
        ],
      },
    ],
  },
  {
    slug: "schule-und-studium",
    title: "Schule und Studium",
    description:
      "Ein Bereich fuer Lernorte, akademische Routinen und den Alltag zwischen JMU, THWS und Innenstadt.",
    overview:
      "Hier entstehen spaeter lesbare Formate fuer Studium, Schule, Arbeitsweisen und Orientierung in Wuerzburgs Bildungslandschaft.",
    accent: "Campus / Lernen / Orientierung",
    readingTime: "5 Min. Lesezeit",
    articles: [
      {
        slug: "studium-alltagstauglich",
        kicker: "Start",
        title: "Wie sich Studium in Wuerzburg schnell alltagstauglich anfuehlt",
        excerpt:
          "Die Stadt macht den Einstieg leicht, weil Wege kurz sind und viele Funktionen eng zusammenliegen.",
        body:
          "Gerade fuer neue Studierende ist Wuerzburg uebersichtlich genug, um schnell ein eigenes System zu entwickeln. Das betrifft Wohnen, Lernen, Mobilitaet und soziale Routinen gleichermassen.",
        paragraphs: [
          "Auch hier ist die Hauptsache eine glaubwuerdige Artikelansicht. Der Text kann daher ausfuehrlich beschreiben, wie neue Routinen entstehen, wie sich Campus und Innenstadt ueberlagern und wie schnell sich ein Gefuehl fuer Wege, Treffpunkte und produktive Zeiten entwickelt. Selbst halb fiktionale Details helfen, solange sie die Flaeche gut fuellen.",
          "Ein Beitrag wie dieser eignet sich hervorragend, um typografische Hierarchien zu testen. Langes Intro, mehrere Lesebloecke, ruhige Serifenschrift in Headlines und danach kompakte Sans-Elemente fuer Meta-Angaben. Genau das soll spaeter auch mit echten Inhalten ueber Schule und Studium funktionieren.",
          "Deshalb ist hier bewusst mehr Material vorhanden, als inhaltlich zwingend noetig waere. Was zaehlt, ist das Verhalten des Frontends: Scrollen, Lesen, Orientierung und das Gefuehl, dass jede Rubrik tatsaechlich in einen Blogpost mit Substanz fuehrt.",
        ],
      },
      {
        slug: "lernorte-zwischen-bibliothek-und-cafe",
        kicker: "Lernen",
        title: "Produktive Orte zwischen Bibliothek, Cafe und Rueckzug",
        excerpt:
          "Lernen funktioniert hier gut, wenn man nicht nur auf institutionelle Orte schaut, sondern auf den ganzen urbanen Kontext.",
        body:
          "Viele gute Lernorte leben von ihrer Kombination: erreichbar, ruhig genug, aber trotzdem eingebunden in den Alltag. Genau diese Mischung macht Wuerzburg fuer Studium und Schule angenehm.",
        paragraphs: [
          "Ein langer Frontend-Text ueber Lernorte darf ruhig ueber Atmosphaere, Tageszeiten, Fensterplaetze und stille Ecken sprechen. Die Logik muss nicht vollkommen dokumentarisch sein. Wichtig ist, dass ein Leser auf einen Tile klickt und dann in einer fein gestalteten Detailseite landet, die glaubhaft zeigt, wie spaeter redaktionelle Inhalte praesentiert werden koennen.",
          "Wenn Abschnitte unterschiedliche Laengen haben, laesst sich ausserdem pruefen, wie Karten, Einzuege und Absaetze im Gesamtbild wirken. Deshalb sind solche Platzhaltertexte nicht bloss Fuellmaterial, sondern ein Werkzeug, um Lesefluss und Rhythmus zu testen.",
          "So entsteht aus dem Thema Lernen ein brauchbarer Design-Case fuer eine ganze Artikelserie: mal naeher am Campus, mal naeher an Cafes, mal ganz im stillen Rueckzug. Das Frontend gewinnt dadurch deutlich an Realismus.",
        ],
      },
      {
        slug: "vorlesung-nebenjob-feierabend",
        kicker: "Rhythmus",
        title: "Zwischen Vorlesung, Nebenjob und Feierabend am Main",
        excerpt:
          "Bildungsalltag besteht nicht nur aus Stundenplaenen, sondern aus einem ganzen Tagesgefuehl innerhalb der Stadt.",
        body:
          "Interessant wird der Blick auf Studium erst dann, wenn man Wege, Treffpunkte, Pausen und soziale Dynamiken mitdenkt. In Wuerzburg ist dieser Ablauf oft kompakter und dadurch entspannter als in groesseren Staedten.",
        paragraphs: [
          "Hier darf ein Artikel wie ein Journal-Text ueber Tagesrhythmen funktionieren: morgens schnell in die Vorlesung, mittags durch die Innenstadt, spaeter ein kurzer Arbeitsblock, abends vielleicht noch ans Wasser oder in ein Cafe. Solche Beschreibungen bauen sofort das richtige Bild fuer ein Bloglayout auf.",
          "Die Seite braucht Masse, damit Headlines, Intro, Body und optionale Seitenelemente glaubhaft miteinander arbeiten. Gerade fuer die Beitragsdetails ist das wichtig, weil die Oberflaeche ohne laengeren Text schnell nur wie ein Kartenraster wirkt.",
          "Mit diesen Absaetzen ist der Weg frei fuer spaetere echte Inhalte. Im Moment simulieren sie vor allem eine hochwertige, lange Leseansicht, die den visuellen Anspruch der Plattform besser traegt.",
        ],
      },
    ],
  },
  {
    slug: "stadtleben",
    title: "Stadtleben",
    description:
      "Alltag, Begegnung und Bewegung zwischen Mainufer, Altstadt, Veranstaltungen und informellen Treffpunkten.",
    overview:
      "Diese Kategorie zeigt Wuerzburg nicht als Sehenswuerdigkeit, sondern als belebte Stadt mit wiederkehrenden Routinen und offenen Orten.",
    accent: "Mainufer / Altstadt / Begegnung",
    readingTime: "4 Min. Lesezeit",
    articles: [
      {
        slug: "sozial-ohne-grosse-inszenierung",
        kicker: "Treffen",
        title: "Wie Wuerzburg ohne grosse Inszenierung sozial funktioniert",
        excerpt:
          "Viele gute Stadtraeume leben hier von Selbstverstaendlichkeit statt von Eventcharakter.",
        body:
          "Bruecke, Ufer, kleine Plaetze und Wege durch die Altstadt funktionieren nicht deshalb gut, weil sie spektakulaer wirken, sondern weil sie sich intuitiv in den Alltag einfuegen.",
        paragraphs: [
          "Ein Beitrag ueber Stadtleben kann hier gross und ruhig erzaehlen, wie soziale Orte eben nicht immer laut oder spektakulaer sein muessen. Gerade die Normalitaet eines Ortes, an dem man sich zufaellig wiedertrifft, ist fuer urbane Atmosphaere oft entscheidender als ein grosses Event. Dieser Gedanke bietet genug Material fuer eine lange Demo-Lesestrecke.",
          "Fuer das Frontend bedeutet das: mehr Text, klarere Lesebloecke und ein Layout, das auch mit langen Passagen stabil bleibt. Man sieht sofort, wie Margins, Typografie und Kartenuebergaenge arbeiten, wenn ein echter Artikelcharakter simuliert wird.",
          "Solange die visuelle Wirkung stimmt, darf der Text sogar ein wenig essayistisch oder loremnah bleiben. Er muss nicht perfekt recherchiert sein, sondern vor allem gut aussehen und den Eindruck eines ausgebauten Journals vermitteln.",
        ],
      },
      {
        slug: "kurze-wege-dichte-stadt",
        kicker: "Bewegung",
        title: "Kurze Wege machen das Stadtleben dichter und leichter",
        excerpt:
          "Wenn Stadt nicht zerfasert, entstehen automatisch mehr spontane Begegnungen und mehr urbane Kontinuitaet.",
        body:
          "Wuerzburg profitiert von seinem Massstab. Man ist schnell woanders, ohne das Gefuehl zu haben, den Kontext zu verlieren. Diese Dichte macht den Alltag lebendiger.",
        paragraphs: [
          "Ein laengerer Text ueber kurze Wege darf wie ein Kommentar zur Stadtform gelesen werden. Man kann beschreiben, wie ein Weg zum Fluss, eine Querung durch die Altstadt oder eine spontane Unterbrechung auf der Bruecke den Tag strukturiert. All das dient hier dazu, ein glaubwuerdiges Story-Template fuers Frontend zu schaffen.",
          "Mit mehreren Abschnitten entsteht eine viel bessere Vorschau darauf, wie spaeter echte Artikel aus Kategorien heraus verlinkt werden. Die Leser sehen nicht nur eine Karte, sondern erleben einen kleinen Uebergang von Navigation zu Inhalt.",
          "Gerade fuer mobile Ansichten ist das wertvoll, weil lange Passagen zeigen, ob Weissraum, Zeilenhoehe und CTA-Zonen auch auf schmaleren Screens angenehm funktionieren.",
        ],
      },
      {
        slug: "veranstaltungen-und-routinen",
        kicker: "Kultur",
        title: "Zwischen Veranstaltungen und stillen Routinen liegt die eigentliche Stadt",
        excerpt:
          "Nicht nur Programme, sondern auch kleine wiederkehrende Gewohnheiten bestimmen das Lebensgefuehl.",
        body:
          "Spannend ist Wuerzburg dort, wo organisierte Kultur und informelles Stadtleben ineinandergreifen. Genau aus dieser Mischung entsteht ein glaubwuerdiger urbaner Charakter.",
        paragraphs: [
          "Dieser Platzhaltertext darf die Stadt als Mischung aus offizieller Kultur und alltaeglicher Wiederholung zeigen. Ein Konzertabend, ein kurzer Spaziergang, ein Umweg ueber das Ufer oder ein vertrauter Treffpunkt vor der Heimfahrt: all das erzeugt Stoff fuer einen langen Editorial-Abschnitt.",
          "Je mehr diese Demo wie ein echter Artikel aussieht, desto besser laesst sich das visuelle System beurteilen. Deshalb ist hier die inhaltliche Strenge zweitrangig. Wichtig ist, dass das Frontend glaubhaft und ausreichend gefuellt wirkt.",
          "So entsteht fuer die gesamte Rubrik Stadtleben eine robuste Testflaeche, auf der spaeter ohne grossen Umbau reale Blogposts landen koennen.",
        ],
      },
    ],
  },
  {
    slug: "orte-und-perspektiven",
    title: "Orte und Perspektiven",
    description:
      "Besondere Plaetze, Aussichtspunkte und Blickachsen, durch die sich Wuerzburg visuell und atmosphaerisch erschliesst.",
    overview:
      "Hier geht es um Orte, die sich einpraegen, weil sie den Charakter der Stadt in einer bestimmten Perspektive sichtbar machen.",
    accent: "Panorama / Blickachsen / Plaetze",
    readingTime: "5 Min. Lesezeit",
    articles: [
      {
        slug: "hoehenlagen-und-aussicht",
        kicker: "Panorama",
        title: "Warum Hoehenlagen in Wuerzburg mehr zeigen als nur Aussicht",
        excerpt:
          "Von oben sieht man nicht nur Schoenheit, sondern auch die Struktur der Stadt als zusammenhaengendes Ganzes.",
        body:
          "Aussichtspunkte sind in Wuerzburg so interessant, weil sie Main, Altstadt, Bruecken und Weinberge in eine einzige lesbare Komposition bringen. Das erzeugt Orientierung und Identitaet zugleich.",
        paragraphs: [
          "Ein ausgedehnter Text ueber Hoehenlagen kann die Stadt langsam entfalten: Dachlinien, Wasser, Tuerme, Hangkanten und die ruhige Weise, in der sich alles zu einem Bild verbindet. Selbst wenn diese Saetze spaeter ersetzt werden, geben sie schon jetzt genau die Tiefe, die ein gutes Artikeltemplate braucht.",
          "Fuer die Gestaltung ist das ideal, weil hero section, Intro und Haupttext eine klarere Beziehung eingehen. Die Seite fuehlt sich dann nicht mehr wie eine Liste, sondern wie ein wirkliches Lesestueck an.",
          "So kann auch ein einfacher Demo-Content eine starke Wirkung haben. Entscheidend ist nicht, ob jeder Satz final ist, sondern ob das Frontend aussieht, als koennte es morgen mit echten langen Texten live gehen.",
        ],
      },
      {
        slug: "orte-die-im-gedaechtnis-bleiben",
        kicker: "Raumgefuehl",
        title: "Plaetze, die man nicht nur besucht, sondern erinnert",
        excerpt:
          "Bestimmte Orte bleiben haengen, weil Licht, Material und Massstab dort besonders gut zusammenarbeiten.",
        body:
          "Ein praegnanter Platz braucht nicht zwingend Spektakel. Oft genuegt eine klare Blickkante, eine starke Fassade oder die Naehe zum Wasser, um einen Ort dauerhaft ins Gedaechtnis zu schreiben.",
        paragraphs: [
          "An dieser Stelle funktioniert ein etwas laengerer, beinahe essayistischer Ton besonders gut. Es geht um Erinnerung, um Stadtraum und um die Art, wie bestimmte Bilder im Kopf bleiben. Solche Themen tragen ein hochwertiges Frontend sehr gut, weil sie automatisch nach grossen Headlines und ruhigen Absaetzen verlangen.",
          "Auch fuer das Testen der visuellen Sprache ist dieser Stil hilfreich. Eine grosszuegige Detailseite mit mehreren Textstufen zeigt viel besser als ein kurzer Absatz, ob das redaktionelle Design wirklich traegt.",
          "Darum ist die inhaltliche Plausibilitaet hier bewusst locker. Der Text muss nicht journalistisch fertig sein, sondern vor allem die Form eines spaeteren Langtextes simulieren.",
        ],
      },
      {
        slug: "perspektiven-die-sofort-wuerzburg-sind",
        kicker: "Stadtbild",
        title: "Perspektiven, in denen Wuerzburg sofort Wuerzburg ist",
        excerpt:
          "Manche Ansichten tragen die ganze Stadt in sich: Wasser, Hang, Tuerme, Festung und das franenkische Licht.",
        body:
          "Genau diese Bilder machen die Stadt wiedererkennbar. Sie sind nicht nur touristisch interessant, sondern wichtig fuer das Gefuehl, einen Ort wirklich begriffen zu haben.",
        paragraphs: [
          "Dieser Artikelblock darf wie ein finales Editorial wirken: ein ruhiger Einstieg, mehrere Gedanken zur Bildhaftigkeit der Stadt und dazwischen genug textliche Fuelle, um den Eindruck eines echten Magazinstuecks zu erzeugen. Das ist exakt der Use Case, den du fuer die Frontend-Ansicht brauchst.",
          "Indem jede Perspektive als eigener Unterartikel aufrufbar wird, entsteht nicht nur ein schoenes Layout, sondern auch eine glaubwuerdige Informationsarchitektur. Kategorien fuehren zu Unterthemen, Unterthemen zu eigenen Artikeln, und alles wirkt wie ein zusammenhaengendes Journal.",
          "Fuer spaetere echte Inhalte kann dieses Grundgeruest unveraendert bestehen bleiben. Heute liefert es vor allem Dichte, Lesefluss und ein deutlich wertigeres Oberflaechengefuehl.",
        ],
      },
    ],
  },
];

export function getBlogCategoryBySlug(slug: string) {
  return blogCategories.find((category) => category.slug === slug);
}

export function getBlogArticleBySlug(categorySlug: string, articleSlug: string) {
  const category = getBlogCategoryBySlug(categorySlug);

  if (!category) return null;

  const article = category.articles.find((entry) => entry.slug === articleSlug);

  if (!article) return null;

  return { category, article };
}
