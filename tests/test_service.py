import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest

from ai_service.application import AnalyzeText
from ai_service.domain import TextRequest, ValidationError, redact_pii
from ai_service.infrastructure import InMemoryRepository, RuleBasedProvider
from ai_service.interfaces import build_use_case


def test_pii_is_redacted_before_analysis():
    result = build_use_case().execute(
        TextRequest("Great product. Email me at a.b@example.com or 555-123-4567."))
    assert "[EMAIL]" in result.redacted_text
    assert "[PHONE]" in result.redacted_text
    assert "example.com" not in result.redacted_text


def test_sentiment_and_keywords():
    result = build_use_case().execute(
        TextRequest("Excellent reliable platform. The platform is fast and amazing."))
    assert result.sentiment == "positive"
    assert "platform" in result.keywords


def test_validation_rejects_empty_and_oversized():
    use_case = build_use_case()
    with pytest.raises(ValidationError):
        use_case.execute(TextRequest("   "))
    with pytest.raises(ValidationError):
        use_case.execute(TextRequest("x" * 5001))


def test_repository_persists_results():
    repo = InMemoryRepository()
    use_case = AnalyzeText(RuleBasedProvider(), repo)
    use_case.execute(TextRequest("Slow broken deploy failed again."))
    saved = repo.list_all()
    assert len(saved) == 1
    assert saved[0].sentiment == "negative"
    assert redact_pii("call 555-123-4567") == "call [PHONE]"
