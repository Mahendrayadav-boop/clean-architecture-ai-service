"""Domain layer: request/result entities and pure text rules."""
from __future__ import annotations

import re
from dataclasses import dataclass

MAX_TEXT_LEN = 5000
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE = re.compile(r"\b\d{3}[-. ]\d{3}[-. ]\d{4}\b")


class ValidationError(ValueError):
    """Raised when a request violates a domain rule."""


@dataclass(frozen=True)
class TextRequest:
    text: str

    def validated(self) -> "TextRequest":
        text = self.text.strip()
        if not text:
            raise ValidationError("text must not be empty")
        if len(text) > MAX_TEXT_LEN:
            raise ValidationError(f"text exceeds {MAX_TEXT_LEN} characters")
        return TextRequest(text)


@dataclass(frozen=True)
class AnalysisResult:
    summary: str
    sentiment: str
    keywords: tuple[str, ...]
    redacted_text: str


def redact_pii(text: str) -> str:
    """Guardrail: strip emails and phone numbers before processing/storage."""
    return _PHONE.sub("[PHONE]", _EMAIL.sub("[EMAIL]", text))
