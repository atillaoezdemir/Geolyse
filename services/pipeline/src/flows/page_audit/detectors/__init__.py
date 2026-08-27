from __future__ import annotations

from .base import Detector
from .english_parity import EnglishParityDetector
from .hreflang import HreflangReciprocityDetector
from .language_metadata import LanguageMetadataDetector
from .structured_data import StructuredDataDetector


# Order defines the order signals are written in; keep related checks together.
DETECTORS: tuple[Detector, ...] = (
    LanguageMetadataDetector(),
    HreflangReciprocityDetector(),
    EnglishParityDetector(),
    StructuredDataDetector(),
)

__all__ = [
    "DETECTORS",
    "Detector",
    "EnglishParityDetector",
    "HreflangReciprocityDetector",
    "LanguageMetadataDetector",
    "StructuredDataDetector",
]
