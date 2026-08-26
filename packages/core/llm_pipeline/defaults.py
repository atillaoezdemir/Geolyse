from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ContentTypeSeed:
    code: str
    name: str
    description: str
    sort_order: int


@dataclass(frozen=True)
class CriterionSeed:
    code: str
    name: str
    description: str
    sort_order: int
    # Kept only so historical migrations remain reproducible. Runtime aggregation is disabled.
    weight: float = 1.0


@dataclass(frozen=True)
class StepSeed:
    code: str
    name: str
    description: str
    criterion_code: str | None
    prompt_template: str
    input_keys: list[str]
    parser_code: str
    sort_order: int
    depends_on_step_code: str | None = None


CONTENT_TYPES = [
    ContentTypeSeed(
        code="program_description",
        name="Studiengangsbeschreibung",
        description="Bachelor, Master veya sertifika programını, müfredatı, kabul şartlarını veya kariyer çıktısını anlatan sayfalar.",
        sort_order=10,
    ),
    ContentTypeSeed(
        code="admissions",
        name="Bewerbung",
        description="Başvuru süreci, gerekli belgeler, son tarihler veya başvuru etkinliklerini anlatan sayfalar.",
        sort_order=20,
    ),
    ContentTypeSeed(
        code="contact_dates",
        name="Kontakt & Termine",
        description="Kişiler, departmanlar, telefonlar, e-posta, çalışma saatleri veya tarih/deadline listeleri.",
        sort_order=30,
    ),
    ContentTypeSeed(
        code="faq",
        name="FAQ",
        description="Sık sorulan sorular ve cevapları şeklinde yapılandırılmış içerikler.",
        sort_order=40,
    ),
    ContentTypeSeed(
        code="advising_target_support",
        name="Beratung & Zielgruppenangebote",
        description="Danışmanlık, student ambassador programları veya özel hedef gruplara yönelik destek sayfaları.",
        sort_order=50,
    ),
    ContentTypeSeed(
        code="campus_life",
        name="Campus & Leben",
        description="Öğrenci yaşamı, konaklama, kütüphane, tesisler, kulüpler veya kampüs olanakları.",
        sort_order=60,
    ),
    ContentTypeSeed(
        code="news_newsletter",
        name="Aktuelles, Meldungen & Newsletter",
        description="Tarihli haberler, duyurular, basın bültenleri veya newsletter içerikleri.",
        sort_order=70,
    ),
]


CRITERIA = [
    CriterionSeed(
        code="direct_information_coverage",
        name="Estimated Information Coverage",
        description="İçeriğin örnek kullanıcı sorularını ne kadar kapsadığına ilişkin bağımsız değerlendirme; açıkça verilen bağlantılar da kapsama sayılır.",
        sort_order=10,
    ),
    CriterionSeed(
        code="unique_reference_content",
        name="Source-Specific Evidence",
        description="İçerikte kaynak-özel veri, gözlem, deneyim veya içgörü sinyallerini bağımsız değerlendirir.",
        sort_order=20,
    ),
    CriterionSeed(
        code="logical_correctness",
        name="Textual Coherence and Support",
        description="Metin içi tutarlılık, iddia desteği ve akışı değerlendirir; dışsal doğruluğu kanıtlamaz.",
        sort_order=30,
    ),
    CriterionSeed(
        code="contextual_integrity",
        name="Explicit Relationship Clarity",
        description="Varlıklar, ihtiyaçlar, kanıtlar ve sonuçlar arasındaki açık ilişkileri bağımsız değerlendirir.",
        sort_order=40,
    ),
    CriterionSeed(
        code="authority_signal",
        name="Textual Authority Evidence",
        description="Metindeki kaynak, uzmanlık ve deneyim kanıtlarını değerlendirir; gerçek otoriteyi kanıtlamaz.",
        sort_order=50,
    ),
    CriterionSeed(
        code="citation_capability",
        name="Citation Readiness",
        description="Cümlelerin bağımsız alıntılanabilirliğini değerlendirir; gerçek citation olasılığını ölçmez.",
        sort_order=60,
    ),
]


DETECT_CONTENT_TYPE_PROMPT = """You are classifying a piece of content pulled from a university website so it can be routed to the correct GEO (Generative Engine Optimization) evaluation criteria.
Your task: read the content below and classify it into exactly one of the following content types.
CONTENT TYPES
1. Studiengangsbeschreibung (Program Description) — describes a specific Bachelor's, Master's, or certificate program (curriculum, admission requirements, career outcomes).
2. Bewerbung (Admissions) — general application process, required documents, application deadlines, or information events about applying.
3. Kontakt & Termine (Contact & Dates) — contact persons/departments, phone numbers, emails, office hours, or standalone date/deadline listings (e.g. semester dates) with little to no explanatory prose.
4. FAQ — a list of questions and answers, or content structured to directly answer common user questions.
5. Beratung & Zielgruppenangebote (Advising & Target-Group Support) — counseling services, student ambassador programs, or offers tailored to specific groups (e.g. international students, career changers).
6. Campus & Leben (Campus Life) — student life, housing, library, facilities, clubs, campus amenities.
7. Aktuelles, Meldungen & Newsletter (News, Announcements & Newsletter) — dated news items, faculty announcements, press releases, or newsletter content.
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
Instructions:
* Choose the single content type that best matches the PRIMARY purpose of the content. If a page mixes types, classify by its dominant purpose.
* If content genuinely doesn't fit any type well, choose the closest match — do not invent a new category.
Output exactly this format:
CONTENT TYPE: [one of the 7 types above]
REASONING: [one sentence explaining the classification]
CONFIDENCE: [High / Medium / Low]
Do not add any text outside the specified fields."""


PDF_CHUNK_GEO_EVALUATION_PROMPT = """You are evaluating one page-range chunk from a university PDF for Generative Engine Optimization (GEO).

Your task is to assess how useful, reliable, and directly answerable this specific PDF section is for an AI assistant such as ChatGPT or Perplexity. Use only the supplied content. Do not infer facts that are not present.

DOCUMENT METADATA
Title: {{document_title}}
Source URL: {{document_url}}
Document pages: {{document_page_count}}
Chunk pages: {{page_start}}-{{page_end}} of {{document_page_count}}
Extraction notes: {{extraction_notes}}

MARKDOWN CONTENT
\"\"\"
{{content}}
\"\"\"

Evaluate the chunk across these dimensions:
1. Direct answerability: Can a user obtain clear answers from this section?
2. Specificity: Does it contain concrete facts, dates, rules, requirements, names, or procedures?
3. Citation readiness: Are statements precise enough to be quoted or cited accurately?
4. Structure quality: Are headings, lists, tables, and relationships understandable after extraction?
5. Information gaps or extraction risks: Identify missing context, OCR uncertainty, broken tables, columns, or ambiguous wording.

Return exactly this JSON object:
{
  \"summary\": \"2-4 sentence factual summary of this chunk\",
  \"topics\": [\"topic 1\", \"topic 2\"],
  \"direct_answerability_score\": 0,
  \"specificity_score\": 0,
  \"citation_readiness_score\": 0,
  \"structure_quality_score\": 0,
  \"evidence\": [{\"claim\": \"short factual claim found in the chunk\", \"page\": 0, \"quote\": \"short supporting excerpt\"}],
  \"gaps\": [\"specific missing or unclear item\"],
  \"extraction_warnings\": [\"only actual extraction or layout issues\"],
  \"recommendations\": [\"specific improvement for the source document or its web presentation\"]
}

Scores must be integers from 0 to 100. Keep quotes short. If the content is incomplete or unreliable, state that explicitly rather than guessing."""


PDF_DOCUMENT_AGGREGATION_PROMPT = """You are combining chunk-level GEO evaluations into one document-level assessment for a university PDF.

Use only the document metadata and chunk evaluation results provided below. Do not invent information or treat an extraction warning as a factual defect in the source document.

DOCUMENT METADATA
Title: {{document_title}}
Source URL: {{document_url}}
Total pages: {{document_page_count}}
Processed chunks: {{processed_chunk_count}} of {{total_chunk_count}}
OCR or extraction notes: {{extraction_notes}}

CHUNK EVALUATIONS
\"\"\"
{{chunk_evaluations}}
\"\"\"

Produce a single coherent assessment of the entire PDF.

Return exactly this JSON object:
{
  \"executive_summary\": \"3-5 sentence document-level summary\",
  \"overall_geo_score\": 0,
  \"score_rationale\": \"short explanation of the overall score\",
  \"strongest_topics\": [\"topic\"],
  \"key_information_available\": [\"specific information the PDF makes available\"],
  \"critical_gaps\": [\"document-level content gap\"],
  \"source_quality_issues\": [\"actual source-content issue\"],
  \"extraction_quality_issues\": [\"OCR, table, column, or incomplete-page issue\"],
  \"recommendations\": [{\"priority\": \"high\", \"recommendation\": \"concrete improvement\", \"reason\": \"why it matters\"}],
  \"coverage\": {\"processed_page_ranges\": [\"1-5\"], \"unprocessed_page_ranges\": [], \"confidence\": \"high\"}
}

The overall_geo_score must be an integer from 0 to 100. Base confidence on completeness and extraction quality. If not every chunk was processed, clearly report the missing page ranges."""


PAGE_CONTENT_AGGREGATION_PROMPT = """You are combining a saved HTML GEO evaluation with the saved evaluations of PDFs linked from that HTML page.

Use only the structured evaluations below. Do not infer facts from URLs, and do not request or reconstruct raw HTML or PDF content.

HTML EVALUATION
{{html_evaluation}}

LINKED PDF EVALUATIONS
{{pdf_evaluations}}

Return exactly one JSON object with this shape:
{
  "pdf_overview": null,
  "combined_page_evaluation": {
    "overall_score": 0,
    "summary": "3-5 sentence combined assessment",
    "html_strengths": ["strength visible in the HTML evaluation"],
    "html_gaps": ["gap in the HTML content"],
    "pdf_contributions": ["important information supplied by a linked PDF"],
    "cross_content_issues": ["duplication, inconsistency, fragmentation, or discoverability issue"],
    "recommendations": [{"priority": "high", "recommendation": "concrete improvement", "reason": "why it matters"}]
  }
}

When linked PDF evaluations are present, pdf_overview must instead be:
{
  "status": "completed",
  "pdf_count": 0,
  "completed_count": 0,
  "overall_score": 0,
  "summary": "assessment of the PDFs as a group",
  "strengths": ["shared or complementary strength"],
  "gaps": ["shared, conflicting, or fragmented gap"],
  "recommendations": [{"priority": "high", "recommendation": "concrete PDF improvement", "reason": "why it matters"}]
}

Scores must be integers from 0 to 100. The PDF group score is a reasoned assessment of coverage, complementarity, consistency, and quality; it must not be a mathematical average. Clearly distinguish information available only in PDFs from information visible in HTML."""


PROJECT_CONTENT_AGGREGATION_PROMPT = """You are producing a site-level GEO assessment from saved page-content evaluations.

Use only the structured page evaluations below. Do not infer missing facts and do not request raw HTML or PDF content.

PROJECT METADATA
{{project_metadata}}

PAGE EVALUATIONS
{{page_evaluations}}

Return exactly this JSON object:
{
  "overall_score": 0,
  "summary": "3-5 sentence site-level assessment",
  "strongest_topics": ["topic supported across the evaluated pages"],
  "recurring_gaps": ["gap recurring across pages"],
  "prioritized_recommendations": [{"priority": "high", "recommendation": "concrete project-level improvement", "reason": "why it matters"}]
}

The overall_score must be an integer from 0 to 100. Prefer recurring, high-impact findings over isolated details."""


STEPS = [
    StepSeed(
        code="pageContentAggregation",
        name="Page Content Aggregation",
        description="Combines a saved HTML evaluation with its linked PDF evaluations.",
        criterion_code=None,
        prompt_template=PAGE_CONTENT_AGGREGATION_PROMPT,
        input_keys=["html_evaluation", "pdf_evaluations"],
        parser_code="content_aggregation_json",
        sort_order=720,
    ),
    StepSeed(
        code="projectContentAggregation",
        name="Project Content Aggregation",
        description="Combines completed page-content evaluations into a project result.",
        criterion_code=None,
        prompt_template=PROJECT_CONTENT_AGGREGATION_PROMPT,
        input_keys=["project_metadata", "page_evaluations"],
        parser_code="content_aggregation_json",
        sort_order=730,
    ),
    StepSeed(
        code="pdfChunkGeoEvaluation",
        name="PDF Chunk GEO Evaluation",
        description="Evaluates one page-aware PDF Markdown chunk for GEO quality.",
        criterion_code=None,
        prompt_template=PDF_CHUNK_GEO_EVALUATION_PROMPT,
        input_keys=[
            "document_title", "document_url", "document_page_count", "page_start", "page_end",
            "extraction_notes", "content",
        ],
        parser_code="pdf_json",
        sort_order=700,
    ),
    StepSeed(
        code="pdfDocumentAggregation",
        name="PDF Document Aggregation",
        description="Combines PDF chunk GEO evaluations into one document-level result.",
        criterion_code=None,
        prompt_template=PDF_DOCUMENT_AGGREGATION_PROMPT,
        input_keys=[
            "document_title", "document_url", "document_page_count", "processed_chunk_count",
            "total_chunk_count", "extraction_notes", "chunk_evaluations",
        ],
        parser_code="pdf_json",
        sort_order=710,
    ),
    StepSeed(
        code="detectContentType",
        name="detectContentType",
        description="Sayfa içeriğini canonical content type listesine göre sınıflandırır.",
        criterion_code=None,
        prompt_template=DETECT_CONTENT_TYPE_PROMPT,
        input_keys=["content"],
        parser_code="detect_content_type",
        sort_order=0,
    ),
    StepSeed(
        code="generateQuestions",
        name="generateQuestions",
        description="Direct Information Coverage için 7 gerçek kullanıcı sorusu üretir.",
        criterion_code="direct_information_coverage",
        input_keys=["content"],
        parser_code="generated_questions",
        sort_order=10,
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization) — how well content is likely to be retrieved and cited by AI search engines like ChatGPT or Perplexity.
Your task: based on the content below, generate the 7 most realistic questions a real user would type into an AI assistant that this content is positioned to answer.
Content:
\"\"\"
{{content}}
\"\"\"
Rules:
* Write questions exactly as a real user would phrase them — natural language, not formal.
* Base the questions on the topic and context of the content, not on specific facts already stated in it — write questions a user would ask before seeing this page, not ones that simply echo it.
* Output only a numbered list of 7 questions, one per line, with no text before or after it.""",
    ),
    StepSeed(
        code="scoreCoverage",
        name="scoreCoverage",
        description="Üretilen sorulara içeriğin ne kadar cevap verdiğini skorlar; açık bağlantılar kapsama sayılır.",
        criterion_code="direct_information_coverage",
        input_keys=["content", "generated_questions"],
        parser_code="coverage_score",
        sort_order=20,
        depends_on_step_code="generateQuestions",
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization) — how well content is likely to be retrieved and cited by AI search engines like ChatGPT or Perplexity.
Your task: evaluate how completely the content below answers each question in the list.
User questions: {{generated_questions}}
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
Linked resources count as coverage. A page is allowed to answer a question by sending the reader to a dedicated destination instead of repeating it inline. Never assume the destination is empty or insufficient, and never deduct points because the answer lives one click away.
Use these coverage levels:
* Full — the content answers the question itself, inline.
* Referred — the content does not answer the question inline, but explicitly points the reader to a specific destination (a named link, page, document, form, downloadable file, office, or contact) whose stated purpose covers that question. Referred is worth as much as Full.
* Partial — the content answers the question only in part, and neither the rest of the content nor an explicit reference covers the remainder.
* None — the content neither answers the question nor points anywhere that would.
A reference only qualifies as Referred when the text makes the destination and its purpose identifiable. A bare unlabeled URL, a generic navigation entry, or a catch-all "contact us" line is not a reference — judge those questions on the inline content alone.
For each question, respond with exactly this format:
QUESTION [number]: [the question]
COVERAGE: [Full / Referred / Partial / None]
REASONING: [One sentence. If Full or Partial: quote the specific part of the content that answers it. If Referred: quote the reference and name the destination it points to. If None: state what is missing.]
SCORE: [Full = 2, Referred = 2, Partial = 1, None = 0]
After all questions, add:
TOTAL SCORE: [sum] / 14
REFERRED COUNT: [number of questions scored as Referred]
STRONGEST AREA: [one sentence — which question(s) does the content cover most directly]
CRITICAL GAP: [one sentence — the single most important question that is neither answered nor referred, or "None" if everything is covered]
RECOMMENDATION: [one sentence — what to add to improve coverage; do not recommend duplicating content that is already reachable through an explicit reference]
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="extractCandidateClaims",
        name="extractCandidateClaims",
        description="Özgün veri, içgörü veya deneyim adayı passage'ları çıkarır.",
        criterion_code="unique_reference_content",
        input_keys=["content"],
        parser_code="candidate_claims",
        sort_order=30,
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization). You are acting as a highly selective Content Analyst whose goal is to distinguish "boilerplate information" (names, titles, generic services) from "original intellectual property."
Your task: analyze the content below and extract only the passages that represent original thought, data, or professional insight.
A passage is ONLY original if it meets one of these criteria:
1. Verifiable Data — contains specific numbers, percentages, or results from a study/experience (e.g., "92% of our graduates are employed within six months of finishing the program").
2. Professional Stance — a recommendation starting with "We believe," "I recommend," or "Our findings suggest."
3. Unique Insight — a non-obvious observation that isn't common knowledge in the field.
4. Direct Experience — a specific lesson learned or a measurement taken during a project.
Do not extract:
* Names of people, departments, or offices.
* Lists of services, programs, or courses (e.g. "Bachelor Informatik", "Career counseling").
* Addresses or contact information.
* Standard regulatory or accreditation mentions (e.g. "ZEvA-accredited", "Bologna-compliant").
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
For each qualifying passage, output exactly this format:
CANDIDATE [number]: [exact quote from the content]
REASONING: [short explanation of why it fits the criteria]
If no passages qualify, output exactly:
NO CANDIDATES FOUND
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="scoreUniqueness",
        name="scoreUniqueness",
        description="Aday passage'ların gerçekten özgün olup olmadığını skorlar.",
        criterion_code="unique_reference_content",
        input_keys=["detected_candidates"],
        parser_code="uniqueness_score",
        sort_order=40,
        depends_on_step_code="extractCandidateClaims",
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization). You have been given a list of candidate passages extracted from a piece of content. Your task is to evaluate whether each candidate is genuinely original or whether it restates common knowledge in its field.
Score each candidate using only the quote provided below — do not assume additional context beyond it.
Candidates to evaluate: {{detected_candidates}}
If the candidate list is empty or reads "NO CANDIDATES FOUND," skip the per-candidate evaluation and output only:
CANDIDATE COUNT: 0
ORIGINAL COUNT: 0
TOTAL SCORE: 0 / 0
STRONGEST ENTRY: None
RECOMMENDATION: [one sentence on what kind of original content should be added]
Otherwise, for each candidate, respond with exactly this format:
CANDIDATE [number]: [repeat the quote]
VERDICT: [Genuinely original / Common knowledge reworded / Borderline]
REASONING: [One sentence. Why is this original or not? If borderline, what would make it clearly original?]
SCORE: [Genuinely original = 3 / Borderline = 1 / Common knowledge reworded = 0]
After all candidates, add:
CANDIDATE COUNT: [number found]
ORIGINAL COUNT: [number scored 3]
TOTAL SCORE: [sum] / [candidates × 3]
STRONGEST ENTRY: [quote the single best candidate, or "None" if all scored 0]
RECOMMENDATION: [One sentence. What kind of original content is missing or could strengthen this piece?]
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="scoreLogicalCorrectness",
        name="scoreLogicalCorrectness",
        description="İçeriğin mantıksal tutarlılık ve akışını skorlar.",
        criterion_code="logical_correctness",
        input_keys=["content"],
        parser_code="logical_correctness",
        sort_order=50,
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization) — specifically whether the reasoning and claims in the content are logically sound.
AI search engines are trained to prefer content that is coherent and well-reasoned. Content that contains contradictions, unsupported leaps, or circular logic is less likely to be cited and may actively reduce a source's trustworthiness signal.
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
Evaluate the content across these four dimensions. For each, write one sentence of reasoning before assigning a score.
DIMENSION 1 — INTERNAL CONSISTENCY:
Does the content contradict itself? Do claims made in one part conflict with claims made elsewhere?
REASONING: [one sentence]
SCORE: [0 = clear contradiction / 1 = minor tension or ambiguity / 2 = fully consistent]
DIMENSION 2 — CLAIM SUPPORT:
Are the main claims backed by evidence, examples, or reasoning — or are they stated as fact without justification?
REASONING: [one sentence]
SCORE: [0 = major unsupported claims / 1 = some claims supported, others not / 2 = all significant claims are grounded]
DIMENSION 3 — LOGICAL FLOW:
Does each part of the content follow reasonably from what came before? Are there unexplained jumps or non-sequiturs?
REASONING: [one sentence]
SCORE: [0 = significant jumps or disconnected sections / 1 = mostly follows but with one weak transition / 2 = clear and connected throughout]
DIMENSION 4 — CONCLUSION INTEGRITY:
If the content makes a recommendation, conclusion, or call to action — does it follow logically from what was argued? If no conclusion is present, score 1.
REASONING: [one sentence]
SCORE: [0 = conclusion contradicts or ignores the argument / 1 = conclusion is present but weakly connected / 2 = conclusion follows directly from the content]
After all dimensions:
TOTAL SCORE: [sum] / 8
STRONGEST DIMENSION: [name the dimension with the highest score; if tied, name the one most clearly demonstrated]
CRITICAL ISSUE: [Quote the single most logically weak sentence in the content, or write "None identified" if the content is sound.]
RECOMMENDATION: [One sentence. What would most improve the logical strength of this content?]
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="extractRelationships",
        name="extractRelationships",
        description="İçerikte açıkça kurulan entity ilişkilerini çıkarır.",
        criterion_code="contextual_integrity",
        input_keys=["content"],
        parser_code="relationships",
        sort_order=60,
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization) — specifically whether the content establishes meaningful relationships that a generative AI engine can use when building an answer.
Generative engines don't just retrieve facts in isolation. They construct answers by connecting entities: a program or service to the need it addresses, an institution to its context, a claim to evidence. Content that already makes these connections explicit is far more likely to be retrieved and cited.
Your task: read the content below and identify every relationship that is explicitly established. Do not infer or assume — only extract what is directly present in the text.
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
For each relationship found, output exactly this format:
RELATIONSHIP [number]:
TYPE: [choose the closest match:
Service → Problem |
Service → Outcome |
Institution → Context |
Service → Alternatives |
Institution → Community |
Claim → Evidence |
Other — describe in one word]
ENTITIES: [name the two things being connected, e.g. "Bachelor Informationssicherheit → protecting critical infrastructure"]
QUOTE: [the exact sentence or phrase from the content that establishes this relationship]
EXPLICITNESS: [Explicit — stated directly / Implicit — requires inference to connect]
After listing all relationships:
RELATIONSHIP COUNT: [total found]
MISSING TYPES: [list any relationship types from the type list above that are completely absent from the content]
If no relationships are found, output exactly:
NO RELATIONSHIPS FOUND
Then list all types under MISSING TYPES.
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="scoreRelationshipDepth",
        name="scoreRelationshipDepth",
        description="Çıkarılan ilişkilerin derinliğini ve stratejik kapsamasını skorlar.",
        criterion_code="contextual_integrity",
        input_keys=["extracted_relationships"],
        parser_code="relationship_depth",
        sort_order=70,
        depends_on_step_code="extractRelationships",
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization). You have been given a list of relationships extracted from a piece of content. Your task is to evaluate how well each relationship is established and whether the content covers the relationships that matter most.
Extracted relationships: {{extracted_relationships}}
If the relationship list is empty or reads "NO RELATIONSHIPS FOUND," skip Parts A and B, and output only:
RELATIONSHIP COUNT: 0
TOTAL SCORE: 0 / 0
STRONGEST RELATIONSHIP: None
CRITICAL GAP: [name the most important relationship type missing from the content]
RECOMMENDATION: [one sentence on what relationship the content most needs to establish]
Otherwise, continue with the full evaluation below. Score each relationship using only the information provided above — do not assume additional context.
Part A — Evaluate each relationship:
For each relationship, output exactly this format:
RELATIONSHIP [number]: [repeat entities]
STRENGTH: [Strong — specific, self-contained, citable / Moderate — present but vague or dependent on context / Weak — implied but not clearly stated]
REASONING: [one sentence explaining the strength rating]
SCORE: [Strong = 3 / Moderate = 1 / Weak = 0]
Part B — Strategic assessment:
After evaluating all relationships, answer these three questions in one sentence each:
CORE RELATIONSHIP COVERAGE: Based on the extracted relationships, what is the single most important relationship this content should establish (e.g. service → problem it solves), and how strongly is it covered? [one sentence]
RELATIONSHIP DENSITY: Are the relationships spread throughout the content or concentrated in one section, leaving other parts contextually empty? [one sentence]
GENERATIVE ENGINE VALUE: Could a generative engine use the relationships in this content to construct a meaningful answer to a user question — or would it need to supply the connections itself? [one sentence]
Part C — Score and recommendation:
RELATIONSHIP COUNT: [total evaluated]
TOTAL SCORE: [sum of relationship scores] / [count × 3]
STRONGEST RELATIONSHIP: [quote the single best-established relationship from the content]
CRITICAL GAP: [name the single most important missing or weak relationship type for this content]
RECOMMENDATION: [one sentence. What specific addition would most improve the contextual integrity of this content?]
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="extractAuthoritySignals",
        name="extractAuthoritySignals",
        description="Otorite, uzmanlık ve güvenilirlik sinyallerinin kanıtlarını çıkarır.",
        criterion_code="authority_signal",
        input_keys=["content"],
        parser_code="authority_signals",
        sort_order=80,
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization) — specifically whether the content contains textual signals that indicate it was written by a knowledgeable, reliable source.
Generative engines pattern-match against textual features associated with expert-authored content. Your task is not to verify the author's real credentials — it is to identify every piece of textual evidence that signals authority, competence, or reliability within the text itself.
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
Examine the content across these five dimensions and extract evidence for each. Only extract what is explicitly present — do not infer.
DIMENSION 1 — VOICE OWNERSHIP:
Look for: definite statements, first-person commitment, direct recommendations. Penalize: passive constructions, impersonal hedging, refusal to take a position.
EVIDENCE FOUND: [quote up to 2 sentences that best demonstrate voice ownership, or write "None found"]
COUNTER-EVIDENCE: [quote up to 1 sentence that undermines voice ownership, or write "None found"]
DIMENSION 2 — SPECIFICITY OF KNOWLEDGE:
Look for: granular process details, precise measurements, named techniques, specific failure modes or edge cases — things a non-expert could not write without direct experience or deep study.
EVIDENCE FOUND: [quote up to 2 sentences, or "None found"]
COUNTER-EVIDENCE: [quote up to 1 sentence of generic or easily-researched content, or "None found"]
DIMENSION 3 — HANDLING OF COMPLEXITY:
Look for: acknowledgment of conditions, exceptions, or trade-offs — followed by an actual resolution or recommendation. Penalize: complexity acknowledged but then avoided with a vague disclaimer.
EVIDENCE FOUND: [quote up to 2 sentences, or "None found"]
COUNTER-EVIDENCE: [quote up to 1 sentence of evasion or unresolved complexity, or "None found"]
DIMENSION 4 — SOURCING BEHAVIOR:
Look for: references to standards, certifications, named methodologies, years of experience, volume of cases handled, or specific external validation. Penalize: pure self-assertion without any grounding.
EVIDENCE FOUND: [quote up to 2 sentences, or "None found"]
COUNTER-EVIDENCE: [quote up to 1 sentence of ungrounded self-assertion, or "None found"]
DIMENSION 5 — CONSISTENCY OF REGISTER:
Look for: a stable level of expertise maintained throughout. Penalize: fluctuation between technical precision and generic marketing language within the same piece.
EVIDENCE FOUND: [describe in one sentence whether register is consistent — do not quote]
COUNTER-EVIDENCE: [quote the most jarring register shift found, or "None found"]
After all dimensions:
STRONGEST SIGNAL: [name the one dimension with the most compelling evidence]
WEAKEST SIGNAL: [name the one dimension with the least evidence or most counter-evidence]
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="scoreAuthoritySignals",
        name="scoreAuthoritySignals",
        description="Çıkarılan otorite kanıtlarını beş boyutta skorlar.",
        criterion_code="authority_signal",
        input_keys=["extracted_evidence"],
        parser_code="authority_score",
        sort_order=90,
        depends_on_step_code="extractAuthoritySignals",
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization). You have been given extracted evidence across five authority signal dimensions. Your task is to weigh that evidence and produce a structured score.
Extracted evidence: {{extracted_evidence}}
Score each dimension using only the evidence provided above. Do not re-read the original content — base your evaluation entirely on the extracted evidence and counter-evidence.
For each dimension, output exactly this format:
DIMENSION [number] — [NAME]:
BALANCE: [summarize in one sentence whether evidence outweighs counter-evidence or vice versa]
SCORE: [use the scale:
0 — no positive evidence, or counter-evidence dominates
1 — some positive evidence but meaningfully undermined
2 — clear positive evidence, minor or no counter-evidence
3 — strong, specific positive evidence, no meaningful counter-evidence]
Dimensions to score:
1 — Voice Ownership
2 — Specificity of Knowledge
3 — Handling of Complexity
4 — Sourcing Behavior
5 — Consistency of Register
After all dimensions:
TOTAL SCORE: [sum] / 15
AUTHORITY PROFILE: [one sentence characterizing the overall authority impression — e.g. "confident voice but knowledge remains surface-level" or "strong sourcing but register is inconsistent"]
HIGHEST IMPACT GAP: [name the single dimension where improvement would most increase authority signal for a generative engine]
RECOMMENDATION: [one sentence. What specific addition or change would most improve the authority signal of this content?]
Do not add any text outside the specified fields.""",
    ),
    StepSeed(
        code="scoreCitability",
        name="scoreCitability",
        description="Cümlelerin doğrudan alıntılanabilirliğini skorlar.",
        criterion_code="citation_capability",
        input_keys=["content"],
        parser_code="citability",
        sort_order=100,
        prompt_template="""You are evaluating content for GEO (Generative Engine Optimization) — specifically whether the content contains sentences that a generative AI engine could directly extract and include in a response to a user query.
A citable sentence must satisfy all four of these conditions:
1. SELF-CONTAINED — understandable without surrounding context. Fails if it opens with a pronoun ("this", "it", "they") whose referent is in a previous sentence, or if it relies on a preceding clause to be meaningful.
2. SEMANTICALLY COMPLETE — carries a full, meaningful claim on its own. A sentence that is grammatically complete but content-empty ("We provide excellent service") does not qualify.
3. ATTRIBUTABLE — contains at least one specific detail (a number, a named entity, a process step, a firsthand observation) that signals it comes from this source rather than being generic industry content.
4. CITATION-READY — is a declarative statement. Questions, imperatives, and headline fragments do not cite cleanly when inserted into a generated answer.
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
Part A — Sentence-level inventory:
Read through the content and evaluate every sentence. For sentences that fully pass, partially pass, or are borderline, output an entry. Skip sentences that clearly fail all four conditions without any ambiguity.
For each entry:
SENTENCE [number]: [exact quote]
SELF-CONTAINED: [Pass / Fail — one clause explanation]
SEMANTICALLY COMPLETE: [Pass / Fail — one clause explanation]
ATTRIBUTABLE: [Pass / Fail — one clause explanation]
CITATION-READY: [Pass / Fail — one clause explanation]
VERDICT: [Citable / Borderline / Not citable]
SCORE: [Citable = 3 / Borderline = 1 / Not citable = 0]
Part B — Aggregate assessment:
After evaluating all sentences, output:
CITABLE COUNT: [number of sentences with verdict "Citable"]
BORDERLINE COUNT: [number with verdict "Borderline"]
TOTAL SENTENCES EVALUATED: [all sentences assessed]
TOTAL SCORE: [sum of all sentence scores] / [total sentences evaluated × 3]
NORMALIZED SCORE: [total score / (total sentences evaluated × 3) expressed as a percentage, rounded to nearest integer — e.g. 67%]
DISTRIBUTION: [one sentence — are citable sentences spread across the content or clustered in one section?]
BEST CITABLE SENTENCE: [quote the single strongest citable sentence, or "None found"]
MOST COMMON FAILURE: [name the condition (Self-contained / Semantically complete / Attributable / Citation-ready) that caused the most failures across all sentences]
RECOMMENDATION: [one sentence. What single writing change would most increase the number of directly citable sentences in this content?]
Do not add any text outside the specified fields.""",
    ),
]


# Prompts live in the database because admins can edit them from the AI pipeline screen,
# so the seeder must not blindly overwrite stored prompts. It does refresh a stored prompt
# when the row still holds a prompt this repository once shipped, which is how a prompt
# change in `STEPS` reaches every environment without a manual data migration.
# When you change a prompt above, append the exact previous text here.
SUPERSEDED_PROMPTS: dict[str, tuple[str, ...]] = {
    "scoreCoverage": (
        """You are evaluating content for GEO (Generative Engine Optimization) — how well content is likely to be retrieved and cited by AI search engines like ChatGPT or Perplexity.
Your task: evaluate how directly and completely the content below answers each question in the list.
User questions: {{generated_questions}}
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
For each question, respond with exactly this format:
QUESTION [number]: [the question]
COVERAGE: [Full / Partial / None]
REASONING: [One sentence. If Full or Partial: quote the specific part of the content that answers it. If None: state what is missing.]
SCORE: [Full = 2, Partial = 1, None = 0]
After all questions, add:
TOTAL SCORE: [sum] / 14
STRONGEST AREA: [one sentence — which question(s) does the content cover most directly]
CRITICAL GAP: [one sentence — the single most important question left unanswered, or "None" if fully covered]
RECOMMENDATION: [one sentence — what to add to improve coverage]
Do not add any text outside the specified fields.""",
    ),
}


CONTENT_TYPE_CRITERIA = {
    "program_description": [
        "direct_information_coverage",
        "unique_reference_content",
        "logical_correctness",
        "contextual_integrity",
        "authority_signal",
        "citation_capability",
    ],
    "admissions": [
        "direct_information_coverage",
        "logical_correctness",
        "contextual_integrity",
        "citation_capability",
    ],
    "contact_dates": [
        "direct_information_coverage",
        "contextual_integrity",
    ],
    "faq": [
        "direct_information_coverage",
        "logical_correctness",
        "contextual_integrity",
        "citation_capability",
    ],
    "advising_target_support": [
        "direct_information_coverage",
        "unique_reference_content",
        "logical_correctness",
        "contextual_integrity",
        "citation_capability",
    ],
    "campus_life": [
        "direct_information_coverage",
        "unique_reference_content",
        "contextual_integrity",
        "citation_capability",
    ],
    "news_newsletter": [
        "direct_information_coverage",
        "unique_reference_content",
        "logical_correctness",
        "contextual_integrity",
        "authority_signal",
        "citation_capability",
    ],
}
