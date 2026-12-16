"""Infrastructure: rule-based fake AI provider + in-memory repository.

Swap RuleBasedProvider for an Azure OpenAI adapter behind AIProviderPort;
swap InMemoryRepository for Postgres/Cosmos DB behind RepositoryPort.
"""
from __future__ import annotations

import re
from collections import Counter

from .domain import AnalysisResult

_POS = {"great", "excellent", "love", "happy", "fast", "reliable", "amazing"}
_NEG = {"bad", "slow", "broken", "hate", "terrible", "error", "fail", "failed"}
_STOP = {"the", "a", "an", "is", "are", "and", "or", "to", "of", "in", "it",
         "this", "that", "with", "for", "on", "was", "were", "i", "we"}


class RuleBasedProvider:
    """Deterministic offline provider: extractive summary + lexicon sentiment."""

    def analyze(self, text: str) -> tuple[str, str, tuple[str, ...]]:
        words = re.findall(r"[a-z]+", text.lower())
        pos = sum(w in _POS for w in words)
        neg = sum(w in _NEG for w in words)
        sentiment = "positive" if pos > neg else "negative" if neg > pos else "neutral"
        keywords = tuple(w for w, _ in Counter(
            w for w in words if w not in _STOP and len(w) > 3).most_common(5))
        summary = text.split(". ")[0].rstrip(".") + "."
        return summary, sentiment, keywords


class InMemoryRepository:
    def __init__(self) -> None:
        self._items: list[AnalysisResult] = []

    def save(self, result: AnalysisResult) -> None:
        self._items.append(result)

    def list_all(self) -> list[AnalysisResult]:
        return list(self._items)
