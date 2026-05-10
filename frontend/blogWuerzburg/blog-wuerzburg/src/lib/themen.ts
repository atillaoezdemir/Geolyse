export type ThemeArticle = {
  title: string;
  kicker: string;
  excerpt: string;
  body: string;
};

export type ThemeTopic = {
  slug: string;
  category: string;
  title: string;
  description: string;
  overview: string;
  accent: string;
  readingTime: string;
  articles: ThemeArticle[];
};

export const themes: ThemeTopic[] = [
  {
    slug: "geschichte",
    category: "Geschichte",
    title: "Residenz, Festung Marienberg und die wiederaufgebaute Altstadt",
    description:
      "Wuerzburg zeigt Geschichte nicht als stilles Denkmal, sondern als lebendige Kulisse zwischen Barock, Rekonstruktion und Alltag.",
    overview:
      "Diese Themenwelt sammelt Perspektiven auf die grossen historischen Marker der Stadt und darauf, wie Vergangenheit heute lesbar bleibt.",
    accent: "Barock / Rekonstruktion / Stadtschichten",
    readingTime: "6 Min. Lesezeit",
    articles: [
      {
        kicker: "Stadtszene",
        title: "Warum die Residenz mehr ist als ein Monument",
        excerpt:
          "Die Wuerzburger Residenz praegt den Ton der Stadt: repraesentativ, offen und immer sichtbar im kulturellen Selbstverstaendnis.",
        body:
          "Als barockes Zentrum wirkt die Residenz nicht isoliert, sondern wie ein Fixpunkt, von dem sich Wege, Blickachsen und kulturelle Erwartungen in die Stadt hinein entfalten. Genau darin liegt ihr moderner Reiz: Sie ist kein abgeschlossenes Objekt, sondern Teil einer lebendigen, urbanen Erzaehlung.",
      },
      {
        kicker: "Perspektive",
        title: "Festung Marienberg als Blickmaschine ueber den Main",
        excerpt:
          "Die Festung verdichtet Topografie, Geschichte und Stadtwahrnehmung in einem einzigen Panorama.",
        body:
          "Von oben wird Wuerzburg lesbar: der Main als Achse, die Alte Mainbruecke als Verbindung, die Altstadt als Geflecht. Die Festung ist deshalb nicht nur ein historischer Ort, sondern eine Art editoriale Ueberschrift der ganzen Stadt.",
      },
      {
        kicker: "Erinnerung",
        title: "Die wiederaufgebaute Altstadt zwischen Verlust und Kontinuitaet",
        excerpt:
          "Nach 1945 entstand kein museales Bild, sondern eine Stadt, die Brueche aufgenommen und weiterentwickelt hat.",
        body:
          "Der Wiederaufbau hat Wuerzburg nicht in eine Kopie der Vergangenheit verwandelt. Interessant ist vielmehr die Balance zwischen Rueckgewinnung historischer Identitaet und dem alltaeglichen Gebrauch als moderne Innenstadt. Genau diese Spannung macht die Altstadt heute glaubwuerdig.",
      },
    ],
  },
  {
    slug: "alltag",
    category: "Alltag",
    title: "Die Alte Mainbruecke als sozialer Mittelpunkt",
    description:
      "Alltag in Wuerzburg spielt sich zwischen Ufer, Bruecke, Altstadt und informellen Treffpunkten ab.",
    overview:
      "Hier geht es um Orte, Bewegungen und Routinen, die Wuerzburg im taeglichen Leben praegen und der Stadt ihren offenen Rhythmus geben.",
    accent: "Bruecke / Ufer / Routinen",
    readingTime: "5 Min. Lesezeit",
    articles: [
      {
        kicker: "Treffpunkt",
        title: "Warum die Alte Mainbruecke mehr als nur eine Verbindung ist",
        excerpt:
          "Sie ist Weg, Aussichtspunkt und sozialer Raum zugleich und gibt der Stadt einen sehr direkten, unverstellten Mittelpunkt.",
        body:
          "Die Bruecke funktioniert in Wuerzburg wie ein urbanes Interface: Menschen gehen hindurch, bleiben stehen, schauen auf den Main und treffen sich ohne grosse Verabredung. Diese Leichtigkeit macht sie zu einem der wichtigsten Orte fuer das Lebensgefuehl der Stadt.",
      },
      {
        kicker: "Bewegung",
        title: "Wie das Mainufer den Tagesrhythmus mitbestimmt",
        excerpt:
          "Zwischen Spazieren, Pendeln und Verweilen entsteht am Wasser ein ruhiger, aber staendig aktiver Stadtraum.",
        body:
          "Das Ufer ist in Wuerzburg nicht bloss Kulisse. Es ist Transitflaeche, Erholungsraum und Blickkante in einem. Dadurch entsteht ein Alltag, der weniger von Hektik als von Abfolgen kleiner Aufenthalte gepraegt ist.",
      },
      {
        kicker: "Innenstadt",
        title: "Altstadt als dichte, aber entspannte Alltagszone",
        excerpt:
          "Die Wege sind kurz, die Nutzungen gemischt und gerade dadurch wirkt das Zentrum kompakt statt ueberladen.",
        body:
          "Wuerzburg profitiert davon, dass viele alltaegliche Funktionen nah beieinander liegen. Man kann studieren, einkaufen, sich treffen und kulturelle Orte erleben, ohne staendig zwischen weit entfernten Inseln zu wechseln. Das gibt der Innenstadt ihre besondere Klarheit.",
      },
    ],
  },
  {
    slug: "bildung",
    category: "Bildung",
    title: "Eine Universitaetsstadt mit dauerhaft produktivem Rhythmus",
    description:
      "JMU und THWS sorgen dafuer, dass Wuerzburg nicht nur historisch wirkt, sondern zugleich jung, offen und international bleibt.",
    overview:
      "Diese Themenwelt blickt auf Lernorte, studentische Routinen und die Frage, wie Bildung den Charakter einer Stadt sichtbar mitformt.",
    accent: "Campus / Lernen / Internationalitaet",
    readingTime: "7 Min. Lesezeit",
    articles: [
      {
        kicker: "Campusleben",
        title: "Warum Wuerzburg trotz Historie nie schwer wirkt",
        excerpt:
          "Die hohe Zahl an Studierenden bringt Leichtigkeit, Aktualitaet und einen staendigen Wechsel an Perspektiven in die Stadt.",
        body:
          "Universitaetsstaedte leben von einem besonderen Spannungsverhaeltnis: Institution und Alltag, Forschung und Kaffeehaus, Vorlesung und Feierabend. In Wuerzburg ist genau diese Mischung sichtbar und sorgt dafuer, dass Geschichte nicht dominant, sondern durchlaessig bleibt.",
      },
      {
        kicker: "Lernorte",
        title: "Zwischen Bibliothek, Cafes und kurzen Wegen",
        excerpt:
          "Die Stadt bietet ein kompaktes Setting, in dem akademischer Alltag eng mit urbanem Leben verzahnt ist.",
        body:
          "Wer in Wuerzburg studiert, bewegt sich nicht zwischen abgeschlossenen Campuswelten, sondern in einer Stadt, in der Lernen und Alltag ineinandergreifen. Das macht den Rhythmus produktiv und zugleich menschlich.",
      },
      {
        kicker: "Atmosphaere",
        title: "Internationale Dynamik in einer mittelgrossen Stadt",
        excerpt:
          "Gerade die Ueberschaubarkeit hilft dabei, internationale Offenheit konkret und alltagstauglich erfahrbar zu machen.",
        body:
          "Wuerzburg ist gross genug fuer Vielfalt und klein genug fuer Orientierung. Das ist fuer viele Studierende ein entscheidender Vorteil: Man findet schnell Zugang, ohne auf kulturelle Breite verzichten zu muessen.",
      },
    ],
  },
  {
    slug: "stadtidentitaet",
    category: "Stadtidentitaet",
    title: "Historisches Ambiente, Natur und modernes Leben im Gleichgewicht",
    description:
      "Wuerzburg erzaehlt sich nicht ueber einzelne Sehenswuerdigkeiten, sondern ueber die Balance aus Landschaft, Kultur und urbanem Alltag.",
    overview:
      "Hier entsteht ein Blick auf die Gesamterscheinung der Stadt: Wie sie aussieht, wie sie sich anfuehlt und warum sie so klar wiedererkennbar ist.",
    accent: "Balance / Atmosphaere / Charakter",
    readingTime: "5 Min. Lesezeit",
    articles: [
      {
        kicker: "Charakter",
        title: "Was Wuerzburg sofort wiedererkennbar macht",
        excerpt:
          "Es ist die Kombination aus Main, Hoehenlagen, Weinbergen und historischer Dichte, die der Stadt ihre praezise Identitaet gibt.",
        body:
          "Viele Staedte besitzen Einzelbilder. Wuerzburg besitzt eine ganze Bildfolge, die zusammenhaengt: Wasser, Bruecke, Hang, Festung, Kirchtuerme, Wein. Dieser Zusammenhang erzeugt ein starkes, aber nicht aufdringliches Profil.",
      },
      {
        kicker: "Massstab",
        title: "Warum die Stadt trotz Qualitaet nie ueberinszeniert wirkt",
        excerpt:
          "Die Staerke Wuerzburgs liegt im richtigen Massstab: praesent, kulturell reich und zugleich angenehm lesbar.",
        body:
          "Gerade weil Wuerzburg keine Megacity ist, bleiben Proportionen nachvollziehbar. Viele Wege, Plaetze und Blickbeziehungen wirken kohärent. Das schafft eine Form von urbaner Ruhe, die schnell als hohe Lebensqualitaet wahrgenommen wird.",
      },
      {
        kicker: "Lebensgefuehl",
        title: "Zwischen Weinkultur, Kulturprogramm und sozialer Offenheit",
        excerpt:
          "Die Stadtidentitaet entsteht nicht nur aus Bauten, sondern aus dem Zusammenspiel von Angeboten, Stimmung und Begegnung.",
        body:
          "Theater, Konzerte, offene Treffpunkte und die fraenkische Weinkultur erzeugen in Wuerzburg eine Lebensart, die weder touristisch noch beliebig wirkt. Sie hat Substanz, weil sie im Alltag verankert ist.",
      },
    ],
  },
];

export function getThemeBySlug(slug: string) {
  return themes.find((theme) => theme.slug === slug);
}
