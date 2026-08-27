from __future__ import annotations

import re
from dataclasses import dataclass


# Function words are the cheapest reliable separator between German and English prose, and they
# keep the audit dependency-free and deterministic. Content words are deliberately excluded
# because university pages mix both languages in names, titles, and program labels.
STOPWORDS: dict[str, frozenset[str]] = {
    "de": frozenset(
        {
            "und", "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem",
            "eines", "einer", "ist", "sind", "war", "wird", "werden", "wurde", "nicht", "auch",
            "auf", "aus", "bei", "mit", "nach", "über", "unter", "vor", "zum", "zur", "für",
            "durch", "sich", "sie", "wir", "ihr", "als", "wenn", "oder", "aber", "dass", "kann",
            "können", "sowie", "bereits", "noch", "schon", "hier", "diese", "dieser", "dieses",
        }
    ),
    "en": frozenset(
        {
            "the", "and", "for", "are", "with", "you", "your", "this", "that", "these", "those",
            "from", "have", "has", "had", "will", "would", "can", "could", "should", "about",
            "into", "over", "under", "after", "before", "their", "there", "which", "while",
            "been", "being", "also", "more", "most", "each", "other", "than", "then", "when",
        }
    ),
}

MINIMUM_MATCHES = 5
MINIMUM_CONFIDENCE = 0.6

_WORD_PATTERN = re.compile(r"[a-zà-ÿäöüß]+", re.IGNORECASE)


@dataclass(frozen=True)
class LanguageGuess:
    language: str | None
    confidence: float


def detect_language(text: str | None, sample_size: int = 800) -> LanguageGuess:
    """Guess the language of page text.

    Returns no language when the sample is too small or the two candidates are too close,
    so the audit reports uncertainty instead of inventing a language.
    """
    if not text:
        return LanguageGuess(language=None, confidence=0.0)

    words = [word.lower() for word in _WORD_PATTERN.findall(text)[:sample_size]]
    if not words:
        return LanguageGuess(language=None, confidence=0.0)

    hits = {
        language: sum(1 for word in words if word in stopwords)
        for language, stopwords in STOPWORDS.items()
    }
    total = sum(hits.values())
    if total < MINIMUM_MATCHES:
        return LanguageGuess(language=None, confidence=0.0)

    language, count = max(hits.items(), key=lambda item: item[1])
    confidence = round(count / total, 4)
    if confidence < MINIMUM_CONFIDENCE:
        return LanguageGuess(language=None, confidence=confidence)
    return LanguageGuess(language=language, confidence=confidence)
