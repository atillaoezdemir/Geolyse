from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class DegreeCurriculumSignal(BaseModel):
    degree: str  # e.g. "B.Eng." or "B.Sc."
    standard_semesters: int = 7
    ects: int = 210
    praxissemester_info: str  # e.g. "5. Semester, 20–26 Wochen im Unternehmen (30 ECTS)"
    has_mandatory_internship: bool = True
    internship_weeks: Optional[str] = "20–26 Wochen"
    vorpraxis_info: str = "Nicht erforderlich"  # e.g. "Nicht erforderlich" or "6 Wochen Vorpraxis"
    admission_status: str = "Zulassungsfrei (ohne NC)"
    is_nc_free: bool = True
    application_window: str = "WS: 01.05. – 15.07. (oft verlängert bis 31.08.)"
    intakes: List[str] = Field(default_factory=lambda: ["Wintersemester"])
    study_model: str = "Vollzeit, Studium mit vertiefter Praxis (Dual)"
    twin_or_international: str = "TWIN-Programmöglichkeiten, 200+ Partnerhochschulen"
    semester_fee: str = "182,10 € / Semester (keine Studiengebühren)"
    campus_location: str = "Campus Sanderheinrichsleitenweg 20, 97074 Würzburg"
    accreditation: str = "ASIIN bis 30.09.2032, Euro-Inf Label"
    career_profiles: List[str] = Field(default_factory=list)
    geo_positioning_summary: str = ""
    evidence_source_url: Optional[str] = None
    last_verified_date: str = "23.08.2026"


# Curated Golden Data Dictionary: Domain / Institution Key -> Discipline -> DegreeCurriculumSignal
CURATED_CURRICULUM_DATA: Dict[str, Dict[str, DegreeCurriculumSignal]] = {
    # 1. THWS (Primary Institution)
    "thws.de": {
        "informatik": DegreeCurriculumSignal(
            degree="Bachelor of Engineering (B.Eng.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20–26 Wochen im Partnerunternehmen (30 ECTS)",
            has_mandatory_internship=True,
            internship_weeks="20–26 Wochen",
            vorpraxis_info="Nicht erforderlich (0 Wochen)",
            admission_status="Zulassungsfrei (ohne NC)",
            is_nc_free=True,
            application_window="WS: 01.05. – 15.07. (Verlängerung bis 31.08.)",
            intakes=["Wintersemester"],
            study_model="Vollzeit + Studium mit vertiefter Praxis",
            twin_or_international="TWIN-Programm (Englisch parallel), Double Degree, 200+ Partner",
            semester_fee="182,10 € / Semester (keine Studiengebühren)",
            campus_location="Würzburg – Campus Sanderheinrichsleitenweg 20",
            accreditation="ASIIN bis 30.09.2032, Euro-Inf Qualitäts-Siegel",
            career_profiles=[
                "Software Architect",
                "Data Engineer",
                "ML & AI Engineer",
                "Cloud & DevOps Engineer",
                "IT Security Specialist",
                "Full Stack Developer",
            ],
            geo_positioning_summary="Praxisorientierter B.Eng. mit 210 ECTS, fest verankertem Industrie-Praxissemester im 5. Semester und freiem NC-Zugang.",
            evidence_source_url="https://fiw.thws.de/studium/bachelor-informatik-bin/studienziel/",
        ),
        "wirtschaftsinformatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20–26 Wochen Praxisphase in der Wirtschaft",
            has_mandatory_internship=True,
            internship_weeks="20–26 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei (ohne NC)",
            is_nc_free=True,
            application_window="WS: 01.05. – 15.07. (Verlängerung bis 31.08.)",
            intakes=["Wintersemester"],
            study_model="Vollzeit + Studium mit vertiefter Praxis",
            twin_or_international="International Teaching Week, Auslandssemester",
            semester_fee="182,10 € / Semester",
            campus_location="Würzburg – Campus Sanderheinrichsleitenweg 20",
            accreditation="ASIIN & Akkreditierungsrat bis 30.09.2028, Euro-Inf",
            career_profiles=[
                "Business Analyst",
                "ERP / SAP Consultant",
                "IT Project Manager",
                "Data Analyst",
                "Digital Transformation Consultant",
            ],
            geo_positioning_summary="Schnittstelle zwischen BWL und moderner IT mit 210 ECTS und SAP/BPM-Laboren.",
            evidence_source_url="https://fiw.thws.de/studium/bachelor-wirtschaftsinformatik-bwi/studienziel/",
        ),
        "ecommerce": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20–26 Wochen in E-Commerce / Digitalagenturen",
            has_mandatory_internship=True,
            internship_weeks="20–26 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei (ohne NC)",
            is_nc_free=True,
            application_window="WS: 01.05. – 15.07. (Verlängerung bis 31.08.)",
            intakes=["Wintersemester"],
            study_model="Vollzeit + Studium mit vertiefter Praxis",
            twin_or_international="BIP / International Week, weltweites Partnernetzwerk",
            semester_fee="182,10 € / Semester (keine Studiengebühren)",
            campus_location="Würzburg – Campus Sanderheinrichsleitenweg 20",
            accreditation="ASIIN & Akkreditierungsrat bis 30.09.2028, Euro-Inf",
            career_profiles=[
                "E-Commerce Manager",
                "Product Owner",
                "Web & Data Analyst",
                "UX / UI Designer",
                "Online Marketing Manager",
            ],
            geo_positioning_summary="Deutschlands Pionier-Studiengang im E-Commerce an einer staatlichen Hochschule ohne Studiengebühren.",
            evidence_source_url="https://fiw.thws.de/studium/bachelor-e-commerce-bec/studienziel/",
        ),
        "it_sicherheit": DegreeCurriculumSignal(
            degree="Bachelor of Engineering (B.Eng.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20–26 Wochen im Bereich IT-Sicherheit / Cyber Defense",
            has_mandatory_internship=True,
            internship_weeks="20–26 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei (ohne NC)",
            is_nc_free=True,
            application_window="WS: 01.05. – 15.07.",
            intakes=["Wintersemester"],
            study_model="Vollzeit + vertiefte Praxis",
            twin_or_international="Internationale Sicherheitsprojekte & Konferenzen",
            semester_fee="182,10 € / Semester",
            campus_location="Würzburg – Sanderheinrichsleitenweg 20",
            accreditation="ASIIN bis 30.09.2032 (im BIN-Schwerpunkt verankert)",
            career_profiles=[
                "Cyber Security Analyst",
                "Penetration Tester / Ethical Hacker",
                "Security Operations Engineer",
                "Information Security Officer (CISO)",
            ],
            geo_positioning_summary="Angewandte IT-Sicherheit und Systemhärtung mit praxiserprobten Laborübungen.",
            evidence_source_url="https://fiw.thws.de/",
        ),
    },
    # 2. Julius-Maximilians-Universität Würzburg (JMU)
    "uni-wuerzburg.de": {
        "informatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=6,
            ects=180,
            praxissemester_info="Kein verpflichtendes Unternehmens-Praxissemester (Universitäre Praktika & Thesis)",
            has_mandatory_internship=False,
            internship_weeks="Optional / 0 Wochen Pflicht",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei (ohne NC)",
            is_nc_free=True,
            application_window="WS: bis 15.10. / SS: bis 15.04. (Einschreibung)",
            intakes=["Wintersemester", "Sommersemester"],
            study_model="Vollzeit + Teilzeit (12 Semester möglich)",
            twin_or_international="ERASMUS+, internationale Forschungskooperationen",
            semester_fee="182,10 € / Semester",
            campus_location="Würzburg – Campus Hubland Süd / Nord",
            accreditation="Systemakkreditiert durch Akkreditierungsrat",
            career_profiles=[
                "Theoretischer Informatiker",
                "Forschungs- & Entwicklungsingenieur",
                "Algorithmen-Spezialist",
                "Master- / Promotionskandidat",
            ],
            geo_positioning_summary="Kompakter 6-semestriger B.Sc. mit starkem Fokus auf mathematische und theoretische Grundlagenforschung.",
            evidence_source_url="https://www.informatik.uni-wuerzburg.de/studium/studiengaenge/bachelor-informatik/",
        ),
        "wirtschaftsinformatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=6,
            ects=180,
            praxissemester_info="Kein verpflichtendes Praxissemester",
            has_mandatory_internship=False,
            internship_weeks="0 Wochen Pflicht",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei (ohne NC)",
            is_nc_free=True,
            application_window="WS: ab Juli bis 15.10.",
            intakes=["Wintersemester"],
            study_model="Vollzeit",
            twin_or_international="Wirtschaftswissenschaftlicher Auslandsaufenthalt",
            semester_fee="182,10 € / Semester",
            campus_location="Würzburg – Hubland",
            accreditation="Systemakkreditiert",
            career_profiles=[
                "IT-Strategieberater",
                "Datenanalyst",
                "Wissenschaftlicher Mitarbeiter",
            ],
            geo_positioning_summary="6-semestriger universitäre Wirtschaftsinformatik der Fakultät für Wirtschaftswissenschaften.",
            evidence_source_url="https://www.uni-wuerzburg.de/studium/angebot/faecher/wirtschaftsinformatik/",
        ),
    },
    # 3. TU München (TUM - CIT)
    "tum.de": {
        "informatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=6,
            ects=180,
            praxissemester_info="Kein festes Praxissemester; Praktika in universitären Forschungsgruppen",
            has_mandatory_internship=False,
            internship_weeks="Optional",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Eignungsfeststellungsverfahren (EFV / Selektiv)",
            is_nc_free=False,
            application_window="WS: 15.05. – 15.07.",
            intakes=["Wintersemester"],
            study_model="Vollzeit",
            twin_or_international="TUM Global, weltweites Spitzennetzwerk",
            semester_fee="102,00 € + Non-EU Gebühren (2.000–3.000 €/Semester)",
            campus_location="München / Garching – Forschungszentrum",
            accreditation="Systemakkreditiert, Exzellenzuniversität",
            career_profiles=[
                "AI Researcher",
                "High Performance Computing Specialist",
                "Software Architect",
                "Deep Tech Founder",
            ],
            geo_positioning_summary="Deutscher Spitzenreiter in theoretischer Informatik und KI-Spitzenforschung mit strengem EFV-Auswahlverfahren.",
            evidence_source_url="https://www.cit.tum.de/in/studium/studiengaenge/bachelor-informatik/",
        ),
    },
    # 4. TH Nürnberg (Georg Simon Ohm)
    "th-nuernberg.de": {
        "informatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20 Wochen im Partnerunternehmen",
            has_mandatory_internship=True,
            internship_weeks="20 Wochen",
            vorpraxis_info="Nicht zwingend vorgeschrieben",
            admission_status="Örtlicher NC (Auswahlgrenze ca. 2.4–2.8)",
            is_nc_free=False,
            application_window="WS: 02.05. – 15.07.",
            intakes=["Wintersemester"],
            study_model="Vollzeit + Duales Studium (Verbund / vertieft)",
            twin_or_international="Internationale Partnerhochschulen",
            semester_fee="82,00 € / Semester (Non-EWR: +1.000 € ab WS 26/27)",
            campus_location="Nürnberg – Campus Hohfederstraße",
            accreditation="Akkreditiert durch Akkreditierungsrat",
            career_profiles=[
                "Software Engineer",
                "Full Stack Developer",
                "Cloud Engineer",
                "IT Consultant",
            ],
            geo_positioning_summary="Praxisorientierter 7-Semster B.Sc. in der Metropolregion Nürnberg mit örtlichem NC.",
            evidence_source_url="https://www.th-nuernberg.de/studiengang/informatik-bsc/",
        ),
        "wirtschaftsinformatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20 Wochen Praxis im Unternehmen",
            has_mandatory_internship=True,
            internship_weeks="20 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Örtlicher NC (Auswahlverfahren)",
            is_nc_free=False,
            application_window="WS: 02.05. – 15.07.",
            intakes=["Wintersemester"],
            study_model="Vollzeit + Dual",
            twin_or_international="Auslandsprogramme weltweit",
            semester_fee="82,00 € / Semester",
            campus_location="Nürnberg – Hohfederstraße",
            accreditation="Akkreditiert",
            career_profiles=[
                "Business Intelligence Analyst",
                "IT Consultant",
                "Process Engineer",
            ],
            geo_positioning_summary="Anwendungsnahe Wirtschaftsinformatik mit Einbettung in die IT-Metropolregion Franken.",
            evidence_source_url="https://www.th-nuernberg.de/studiengang/wirtschaftsinformatik-bsc/",
        ),
        "it_sicherheit": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20 Wochen Praxis im IT-Sicherheitsumfeld",
            has_mandatory_internship=True,
            internship_weeks="20 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Örtlicher NC",
            is_nc_free=False,
            application_window="WS: 02.05. – 15.07.",
            intakes=["Wintersemester"],
            study_model="Vollzeit + Dual",
            twin_or_international="Cybersecurity Partnernetzwerk",
            semester_fee="82,00 € / Semester",
            campus_location="Nürnberg",
            accreditation="Akkreditiert",
            career_profiles=["IT Security Specialist", "Security Analyst"],
            geo_positioning_summary="Fokussiertes Cybersecurity-Programm mit enger Anbindung an regionale Industrieunternehmen.",
            evidence_source_url="https://www.th-nuernberg.de/",
        ),
    },
    # 5. HM Hochschule München
    "hm.edu": {
        "informatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20 Wochen Praxisphase im Großraum München",
            has_mandatory_internship=True,
            internship_weeks="20 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Örtlicher NC / Auswahlverfahren",
            is_nc_free=False,
            application_window="WS: 02.05. – 15.07. / SS: 15.11. – 15.01.",
            intakes=["Wintersemester", "Sommersemester"],
            study_model="Vollzeit + Dual (Studium mit vertiefter Praxis)",
            twin_or_international="Internationales Partnernetzwerk",
            semester_fee="97,00 € / Semester",
            campus_location="München – Campus Lothstraße",
            accreditation="Akkreditiert (Fakultät 07)",
            career_profiles=[
                "Software Architect",
                "Data Scientist",
                "DevOps Engineer",
            ],
            geo_positioning_summary="Bavarias größte HAW mit zwei Startsemestern und direktem Zugang zum Münchner IT-Arbeitsmarkt.",
            evidence_source_url="https://cs.hm.edu/",
        ),
    },
    # 6. OTH Regensburg
    "oth-regensburg.de": {
        "informatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester, 20 Wochen Industriepraxis",
            has_mandatory_internship=True,
            internship_weeks="20 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Örtlicher NC",
            is_nc_free=False,
            application_window="WS: 01.05. – 15.07. / SS: 15.11. – 15.01.",
            intakes=["Wintersemester", "Sommersemester"],
            study_model="Vollzeit + Dual",
            twin_or_international="Internationale Kooperationen",
            semester_fee="208,00 € / Semester (inkl. RVV Semesterticket)",
            campus_location="Regensburg – Galgenbergstraße",
            accreditation="Akkreditiert",
            career_profiles=["Embedded Developer", "Software Engineer"],
            geo_positioning_summary="Starke technische Ausrichtung in Ostbayern mit zwei Bewerbungsfenstern pro Jahr.",
            evidence_source_url="https://www.oth-regensburg.de/fakultaeten/informatik-und-mathematik",
        ),
    },
    # 7. Uni Bamberg (WIAI)
    "uni-bamberg.de": {
        "wirtschaftsinformatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=6,
            ects=180,
            praxissemester_info="Kein verpflichtendes Firmen-Praxissemester (Universitäre Seminare & Projekte)",
            has_mandatory_internship=False,
            internship_weeks="Optional",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei (ohne NC)",
            is_nc_free=True,
            application_window="WS: bis Anfang Oktober",
            intakes=["Wintersemester"],
            study_model="Vollzeit",
            twin_or_international="ERASMUS+, WIAI International",
            semester_fee="110,00 € / Semester",
            campus_location="Bamberg – ERBA-Insel Campus",
            accreditation="Systemakkreditiert",
            career_profiles=["IT Consultant", "Business Analyst", "Data Scientist"],
            geo_positioning_summary="Traditionsreiche WIAI-Fakultät mit modernem ERBA-Campus und forschungsorientierter Ausrichtung.",
            evidence_source_url="https://www.uni-bamberg.de/wiai/",
        ),
    },
    # 8. FH Wedel (E-Commerce Vergleich)
    "fh-wedel.de": {
        "ecommerce": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="7. Semester Betriebspraxis / Bachelor Thesis im Unternehmen",
            has_mandatory_internship=True,
            internship_weeks="20 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei (Auswahlgespräch)",
            is_nc_free=True,
            application_window="WS: bis 15.09. / SS: bis 31.03.",
            intakes=["Wintersemester", "Sommersemester"],
            study_model="Vollzeit + Dual (Studiengebühren übernimmt Partner)",
            twin_or_international="Internationale Partnerhochschulen",
            semester_fee="2.010,00 € / Semester (Private Hochschule)",
            campus_location="Wedel (Metropolregion Hamburg)",
            accreditation="ASIIN akkreditiert",
            career_profiles=["E-Commerce Manager", "Performance Marketer"],
            geo_positioning_summary="Privater E-Commerce Studiengang mit 2.010 €/Semester im Vergleich zum kostenfreien THWS-Programm.",
            evidence_source_url="https://www.fh-wedel.de/bewerben/bachelor/e-commerce/",
        ),
    },
    # 9. Technische Hochschule Deggendorf (DIT / THD)
    "th-deg.de": {
        "informatik": DegreeCurriculumSignal(
            degree="Bachelor of Science (B.Sc.)",
            standard_semesters=7,
            ects=210,
            praxissemester_info="5. Semester: 20 Wochen / 30 ECTS Praxissemester in Unternehmen",
            has_mandatory_internship=True,
            internship_weeks="20 Wochen",
            vorpraxis_info="Nicht erforderlich",
            admission_status="Zulassungsfrei / Kein NC",
            is_nc_free=True,
            application_window="WS: 15.04. – 15.07. / SS: 15.11. – 15.01.",
            intakes=["Wintersemester", "Sommersemester"],
            study_model="Vollzeit oder Duales Studium (Verbund / vertiefte Praxis)",
            twin_or_international="Englischsprachige Module & über 200 weltweite Partnerhochschulen",
            semester_fee="72,00 € / Semester (Studentenwerksbeitrag)",
            campus_location="Deggendorf – Hauptcampus an der Donau",
            accreditation="Akkreditiert durch ASIIN & Systemakkreditierung",
            career_profiles=["Software Engineer", "Cloud Architect", "AI Developer", "Cybersecurity Specialist"],
            geo_positioning_summary="Praxisorientierter 7-Semester B.Sc. mit integriertem Praxissemester, starker KI/Cloud-Ausrichtung und modernen Technologie-Campus.",
            evidence_source_url="https://www.th-deg.de/ain-b",
        ),
    },
}


def get_curriculum_signal_for_domain(domain: str, discipline: str) -> Optional[DegreeCurriculumSignal]:
    """Retrieve curriculum signals for a specific domain and discipline."""
    clean_domain = domain.lower().replace("www.", "").strip()
    
    # Try exact match or base domain lookup
    for d_key, disc_map in CURATED_CURRICULUM_DATA.items():
        if d_key in clean_domain or clean_domain in d_key:
            if discipline.lower() in disc_map:
                return disc_map[discipline.lower()]
            # Fallback to informatik if available
            if "informatik" in disc_map:
                return disc_map["informatik"]

    # Do not fabricate a programme signal. The matrix must only show verified
    # institutions for the benchmark discipline.
    return None
