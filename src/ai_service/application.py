"""Application layer: AnalyzeText use case over provider/repository ports."""
from __future__ import annotations

from typing import Protocol

from .domain import AnalysisResult, TextRequest, redact_pii


class AIProviderPort(Protocol):
    def analyze(self, text: str) -> tuple[str, str, tuple[str, ...]]:
        """Return (summary, sentiment, keywords)."""
        ...


class RepositoryPort(Protocol):
    def save(self, result: AnalysisResult) -> None: ...
    def list_all(self) -> list[AnalysisResult]: ...


class AnalyzeText:
    """Validate -> redact PII -> analyze -> persist. Provider-agnostic."""

    def __init__(self, provider: AIProviderPort, repo: RepositoryPort) -> None:
        self._provider, self._repo = provider, repo

    def execute(self, request: TextRequest) -> AnalysisResult:
        clean = request.validated()
        redacted = redact_pii(clean.text)
        summary, sentiment, keywords = self._provider.analyze(redacted)
        result = AnalysisResult(summary, sentiment, keywords, redacted)
        self._repo.save(result)
        return result
