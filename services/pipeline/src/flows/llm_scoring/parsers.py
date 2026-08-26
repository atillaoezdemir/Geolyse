from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class ParsedStepOutput:
    parsed_output: dict[str, object]
    parse_status: str
    score: float | None = None
    score_max: float | None = None
    summary: str | None = None
    gaps: list[str] | None = None
    recommendations: list[str] | None = None


Parser = Callable[[str], ParsedStepOutput]

_EMPHASIS_PATTERN = re.compile(r"\*\*|__")
_LINE_PREFIX_PATTERN = re.compile(r"(?m)^[ \t]*(?:>[ \t]*)*(?:#{1,6}[ \t]*)?(?:[-*+•][ \t]+)?")


def parse_step_output(parser_code: str, raw_response: str) -> ParsedStepOutput:
    parser = PARSERS.get(parser_code)
    if parser is None:
        return ParsedStepOutput(
            parsed_output={"raw": raw_response},
            parse_status="unsupported_parser",
            gaps=[f"Unsupported parser: {parser_code}"],
        )

    try:
        return parser(raw_response)
    except Exception as exc:
        return ParsedStepOutput(
            parsed_output={"raw": raw_response, "parse_error": str(exc)},
            parse_status="parse_failed",
            gaps=["LLM response could not be parsed into the expected step format."],
        )


def parse_detect_content_type(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    content_type = _field(raw, "CONTENT TYPE")
    reasoning = _field(raw, "REASONING")
    confidence = _field(raw, "CONFIDENCE")
    parsed: dict[str, object] = {
        "content_type": content_type,
        "reasoning": reasoning,
        "confidence": confidence,
    }
    return ParsedStepOutput(
        parsed_output=parsed,
        parse_status="parsed" if content_type else "parse_failed",
        summary=reasoning,
        gaps=[] if content_type else ["Content type line is missing."],
    )


def parse_generated_questions(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    questions = [
        match.group(2).strip()
        for match in re.finditer(r"(?m)^\s*(\d+)[.)]\s+(.+?)\s*$", raw)
    ]
    return ParsedStepOutput(
        parsed_output={"questions": questions},
        parse_status="parsed" if questions else "parse_failed",
        summary=f"{len(questions)} generated questions" if questions else None,
        gaps=[] if questions else ["No numbered questions were found."],
    )


def parse_candidate_claims(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    if "NO CANDIDATES FOUND" in raw.upper():
        return ParsedStepOutput(
            parsed_output={"candidates": []},
            parse_status="parsed",
            summary="No candidate claims found",
            gaps=["No original candidate claims were found."],
        )

    candidates = []
    pattern = re.compile(
        _block("CANDIDATE")
        + r"(?P<quote>.*?)"
        + _optional_field("REASONING", "reasoning")
        + _block_end("CANDIDATE"),
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        candidates.append(
            {
                "number": int(match.group("index")),
                "quote": _clean(match.group("quote")),
                "reasoning": _clean(match.group("reasoning") or ""),
            }
        )
    return ParsedStepOutput(
        parsed_output={"candidates": candidates},
        parse_status="parsed" if candidates else "parse_failed",
        summary=f"{len(candidates)} candidate claims",
        gaps=[] if candidates else ["Candidate format was not found."],
    )


def parse_relationships(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    if "NO RELATIONSHIPS FOUND" in raw.upper():
        return ParsedStepOutput(
            parsed_output={
                "relationships": [],
                "relationship_count": 0,
                "missing_types": _field(raw, "MISSING TYPES"),
            },
            parse_status="parsed",
            gaps=[_field(raw, "MISSING TYPES") or "No relationships found."],
        )

    relationships = []
    pattern = re.compile(
        _block("RELATIONSHIP")
        + _optional_field("TYPE", "type")
        + _required_field("ENTITIES", "entities")
        + _required_field("QUOTE", "quote")
        + _required_field("EXPLICITNESS", "explicitness")
        + _block_end("RELATIONSHIP", "RELATIONSHIP COUNT"),
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        relationships.append(
            {
                "number": int(match.group("index")),
                "type": _clean(match.group("type") or ""),
                "entities": _clean(match.group("entities")),
                "quote": _clean(match.group("quote")),
                "explicitness": _clean(match.group("explicitness")),
            }
        )
    return ParsedStepOutput(
        parsed_output={
            "relationships": relationships,
            "relationship_count": _int_field(raw, "RELATIONSHIP COUNT") or len(relationships),
            "missing_types": _field(raw, "MISSING TYPES"),
        },
        parse_status="parsed" if relationships else "parse_failed",
        summary=f"{len(relationships)} relationships",
        gaps=[] if relationships else ["Relationship format was not found."],
    )


def parse_authority_signals(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    dimensions = _parse_dimension_blocks(raw, fields=["EVIDENCE FOUND", "COUNTER-EVIDENCE"])
    strongest = _field(raw, "STRONGEST SIGNAL")
    weakest = _field(raw, "WEAKEST SIGNAL")
    return ParsedStepOutput(
        parsed_output={
            "dimensions": dimensions,
            "strongest_signal": strongest,
            "weakest_signal": weakest,
        },
        parse_status="parsed" if dimensions else "parse_failed",
        summary=strongest,
        gaps=[weakest] if weakest else [],
    )


def parse_coverage_score(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    questions = []
    pattern = re.compile(
        _block("QUESTION")
        + r"(?P<question>.*?)"
        + _required_field("COVERAGE", "coverage")
        + _required_field("REASONING", "reasoning")
        + _score_field(),
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        questions.append(
            {
                "number": int(match.group("index")),
                "question": _clean(match.group("question")),
                "coverage": _clean(match.group("coverage")),
                "reasoning": _clean(match.group("reasoning")),
                "score": int(match.group("score")),
            }
        )
    referred_count = _int_field(raw, "REFERRED COUNT")
    if referred_count is None:
        referred_count = sum(
            1 for question in questions if str(question["coverage"]).lower().startswith("referred")
        )
    return _score_result(
        raw=raw,
        parsed={"questions": questions, "referred_count": referred_count},
        summary=_field(raw, "STRONGEST AREA"),
        gap=_field(raw, "CRITICAL GAP"),
        recommendation=_field(raw, "RECOMMENDATION"),
        require=bool(questions),
    )


def parse_uniqueness_score(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    candidates = []
    pattern = re.compile(
        _block("CANDIDATE")
        + r"(?P<quote>.*?)"
        + _required_field("VERDICT", "verdict")
        + _required_field("REASONING", "reasoning")
        + _score_field(),
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        candidates.append(
            {
                "number": int(match.group("index")),
                "quote": _clean(match.group("quote")),
                "verdict": _clean(match.group("verdict")),
                "reasoning": _clean(match.group("reasoning")),
                "score": int(match.group("score")),
            }
        )
    return _score_result(
        raw=raw,
        parsed={
            "candidates": candidates,
            "candidate_count": _int_field(raw, "CANDIDATE COUNT"),
            "original_count": _int_field(raw, "ORIGINAL COUNT"),
            "strongest_entry": _field(raw, "STRONGEST ENTRY"),
        },
        summary=_field(raw, "STRONGEST ENTRY"),
        recommendation=_field(raw, "RECOMMENDATION"),
        require="TOTAL SCORE:" in raw,
    )


def parse_logical_correctness(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    return _score_result(
        raw=raw,
        parsed={
            "dimensions": _parse_dimension_blocks(raw, fields=["REASONING", "SCORE"]),
            "strongest_dimension": _field(raw, "STRONGEST DIMENSION"),
            "critical_issue": _field(raw, "CRITICAL ISSUE"),
        },
        summary=_field(raw, "STRONGEST DIMENSION"),
        gap=_field(raw, "CRITICAL ISSUE"),
        recommendation=_field(raw, "RECOMMENDATION"),
        require="TOTAL SCORE:" in raw,
    )


def parse_relationship_depth(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    relationships = []
    pattern = re.compile(
        _block("RELATIONSHIP")
        + r"(?P<entities>.*?)"
        + _required_field("STRENGTH", "strength")
        + _required_field("REASONING", "reasoning")
        + _score_field(),
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        relationships.append(
            {
                "number": int(match.group("index")),
                "entities": _clean(match.group("entities")),
                "strength": _clean(match.group("strength")),
                "reasoning": _clean(match.group("reasoning")),
                "score": int(match.group("score")),
            }
        )
    return _score_result(
        raw=raw,
        parsed={
            "relationships": relationships,
            "relationship_count": _int_field(raw, "RELATIONSHIP COUNT"),
            "strongest_relationship": _field(raw, "STRONGEST RELATIONSHIP"),
            "core_relationship_coverage": _field(raw, "CORE RELATIONSHIP COVERAGE"),
            "relationship_density": _field(raw, "RELATIONSHIP DENSITY"),
            "generative_engine_value": _field(raw, "GENERATIVE ENGINE VALUE"),
        },
        summary=_field(raw, "STRONGEST RELATIONSHIP"),
        gap=_field(raw, "CRITICAL GAP"),
        recommendation=_field(raw, "RECOMMENDATION"),
        require="TOTAL SCORE:" in raw,
    )


def parse_authority_score(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    return _score_result(
        raw=raw,
        parsed={
            "dimensions": _parse_dimension_blocks(raw, fields=["BALANCE", "SCORE"]),
            "authority_profile": _field(raw, "AUTHORITY PROFILE"),
            "highest_impact_gap": _field(raw, "HIGHEST IMPACT GAP"),
        },
        summary=_field(raw, "AUTHORITY PROFILE"),
        gap=_field(raw, "HIGHEST IMPACT GAP"),
        recommendation=_field(raw, "RECOMMENDATION"),
        require="TOTAL SCORE:" in raw,
    )


def parse_citability(raw: str) -> ParsedStepOutput:
    raw = _normalize(raw)
    sentences = []
    pattern = re.compile(
        _block("SENTENCE")
        + r"(?P<sentence>.*?)"
        + _required_field("SELF-CONTAINED", "self_contained")
        + _required_field("SEMANTICALLY COMPLETE", "complete")
        + _required_field("ATTRIBUTABLE", "attributable")
        + _required_field("CITATION-READY", "citation_ready")
        + _required_field("VERDICT", "verdict")
        + _score_field(),
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        sentences.append(
            {
                "number": int(match.group("index")),
                "sentence": _clean(match.group("sentence")),
                "self_contained": _clean(match.group("self_contained")),
                "semantically_complete": _clean(match.group("complete")),
                "attributable": _clean(match.group("attributable")),
                "citation_ready": _clean(match.group("citation_ready")),
                "verdict": _clean(match.group("verdict")),
                "score": int(match.group("score")),
            }
        )
    return _score_result(
        raw=raw,
        parsed={
            "sentences": sentences,
            "citable_count": _int_field(raw, "CITABLE COUNT"),
            "borderline_count": _int_field(raw, "BORDERLINE COUNT"),
            "total_sentences_evaluated": _int_field(raw, "TOTAL SENTENCES EVALUATED"),
            "normalized_score": _field(raw, "NORMALIZED SCORE"),
            "best_citable_sentence": _field(raw, "BEST CITABLE SENTENCE"),
            "most_common_failure": _field(raw, "MOST COMMON FAILURE"),
        },
        summary=_field(raw, "BEST CITABLE SENTENCE"),
        gap=_field(raw, "MOST COMMON FAILURE"),
        recommendation=_field(raw, "RECOMMENDATION"),
        require="TOTAL SCORE:" in raw,
    )


PARSERS: dict[str, Parser] = {
    "detect_content_type": parse_detect_content_type,
    "generated_questions": parse_generated_questions,
    "coverage_score": parse_coverage_score,
    "candidate_claims": parse_candidate_claims,
    "uniqueness_score": parse_uniqueness_score,
    "logical_correctness": parse_logical_correctness,
    "relationships": parse_relationships,
    "relationship_depth": parse_relationship_depth,
    "authority_signals": parse_authority_signals,
    "authority_score": parse_authority_score,
    "citability": parse_citability,
    "pdf_json": lambda raw: parse_json_object(raw),
    "content_aggregation_json": lambda raw: parse_json_object(raw),
}


def parse_json_object(raw: str) -> ParsedStepOutput:
    candidate = raw.strip()
    if candidate.startswith("```"):
        candidate = candidate.split("\n", 1)[1] if "\n" in candidate else ""
        if candidate.endswith("```"):
            candidate = candidate[:-3]
    payload = json.loads(candidate.strip())
    if not isinstance(payload, dict):
        raise ValueError("LLM response must be a JSON object")
    score = (
        payload.get("overall_score")
        if "overall_score" in payload
        else payload.get("overall_geo_score")
    )
    summary = payload.get("summary") or payload.get("executive_summary")
    return ParsedStepOutput(
        parsed_output=payload,
        parse_status="parsed",
        score=float(score) if isinstance(score, (int, float)) and not isinstance(score, bool) else None,
        score_max=100 if isinstance(score, (int, float)) and not isinstance(score, bool) else None,
        summary=summary if isinstance(summary, str) else None,
    )


def _score_result(
    raw: str,
    parsed: dict[str, object],
    summary: str | None = None,
    gap: str | None = None,
    recommendation: str | None = None,
    require: bool = True,
) -> ParsedStepOutput:
    score, score_max = _total_score(raw)
    parsed.update(
        {
            "total_score": score,
            "score_max": score_max,
            "recommendation": recommendation,
        }
    )
    if gap:
        parsed["gap"] = gap
    return ParsedStepOutput(
        parsed_output=parsed,
        parse_status="parsed" if require and score is not None else "parse_failed",
        score=score,
        score_max=score_max,
        summary=summary,
        gaps=[gap] if gap and gap.lower() not in {"none", "none identified"} else [],
        recommendations=[recommendation] if recommendation else [],
    )


def _normalize(raw: str) -> str:
    """Strip the markdown decoration LLMs add around the requested plain-label format.

    The step prompts ask for bare `LABEL: value` lines, but responses regularly arrive
    with `**LABEL:**`, bullet or heading prefixes, or CRLF line endings. Removing that
    decoration up front keeps every label pattern below matching the same shapes.
    """
    if not raw:
        return ""
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = _EMPHASIS_PATTERN.sub("", text)
    return _LINE_PREFIX_PATTERN.sub("", text)


def _label(label: str) -> str:
    """A field label, guarded so it cannot match the tail of a longer label.

    Labels are upper case, so a label preceded by another upper-case word belongs to a
    longer label. Without that guard `SCORE:` would also match inside `TOTAL SCORE:`, and
    a block missing its own score line would swallow the aggregate one. The guard stays
    case sensitive even though the surrounding patterns are compiled case insensitively.
    """
    return rf"(?<!\w)(?-i:(?<![A-Z] )){label}\s*:"


def _block(label: str) -> str:
    """Start of a numbered block, tolerating `LABEL 1:` and `LABEL [1]:`."""
    return rf"(?<!\w){label}\s*\[?\s*(?P<index>\d+)\s*\]?\s*:\s*"


def _required_field(label: str, group: str) -> str:
    return rf"\s*{_label(label)}\s*(?P<{group}>.*?)"


def _optional_field(label: str, group: str) -> str:
    return rf"(?:\s*{_label(label)}\s*(?P<{group}>.*?))?"


def _score_field() -> str:
    return rf"\s*{_label('SCORE')}\s*\[?\s*(?P<score>\d+)"


def _block_end(label: str, *extra_labels: str) -> str:
    terminators = [rf"(?<!\w){label}\s*\[?\s*\d+\s*\]?\s*:"]
    terminators.extend(rf"(?<!\w){extra}\s*:" for extra in extra_labels)
    return r"(?=\s*(?:" + "|".join(terminators) + r")|\Z)"


def _field(raw: str, label: str) -> str | None:
    pattern = re.compile(
        rf"(?mi)^[ \t]*{re.escape(label)}\s*:\s*(?P<value>.*?)"
        rf"(?=\n[ \t]*[A-Z][A-Z \-/()0-9—]+\s*:|\Z)",
        re.DOTALL,
    )
    match = pattern.search(raw)
    if not match:
        return None
    return _clean(match.group("value"))


def _int_field(raw: str, label: str) -> int | None:
    value = _field(raw, label)
    if not value:
        return None
    match = re.search(r"\d+", value)
    return int(match.group(0)) if match else None


def _total_score(raw: str) -> tuple[float | None, float | None]:
    match = re.search(
        r"(?mi)^[ \t]*TOTAL SCORE\s*:\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", raw
    )
    if not match:
        return None, None
    return float(match.group(1)), float(match.group(2))


def _parse_dimension_blocks(raw: str, fields: list[str]) -> list[dict[str, object]]:
    dimensions = []
    pattern = re.compile(
        r"DIMENSION\s*\[?\s*(\d+)\s*\]?\s*[—:-]\s*(?P<name>.*?)"
        r"(?=\nDIMENSION\s*\[?\s*\d+\s*\]?\s*[—:-]|\nAfter all dimensions:|\Z)",
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        body = match.group(0)
        parsed_fields: dict[str, object] = {
            "number": int(match.group(1)),
            "name": _clean(match.group("name").splitlines()[0]),
        }
        for field in fields:
            parsed_fields[field.lower().replace("-", "_").replace(" ", "_")] = _field(body, field)
        dimensions.append(parsed_fields)
    return dimensions


def _clean(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value).strip()
