"""Interfaces: CLI demo + optional FastAPI app factory (composition root)."""
from .application import AnalyzeText
from .domain import TextRequest
from .infrastructure import InMemoryRepository, RuleBasedProvider


def build_use_case() -> AnalyzeText:
    return AnalyzeText(RuleBasedProvider(), InMemoryRepository())


def create_app():
    """FastAPI adapter — imported lazily so core tests need no web deps.

    Run: PYTHONPATH=src uvicorn ai_service.interfaces:create_app --factory
    """
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel

    from .domain import ValidationError

    class AnalyzeIn(BaseModel):
        text: str

    app = FastAPI(title="Clean Architecture AI Service")
    use_case = build_use_case()

    @app.post("/analyze")
    def analyze(payload: AnalyzeIn):
        try:
            result = use_case.execute(TextRequest(payload.text))
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return {"summary": result.summary, "sentiment": result.sentiment,
                "keywords": list(result.keywords),
                "redacted_text": result.redacted_text}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


def main() -> None:
    use_case = build_use_case()
    result = use_case.execute(TextRequest(
        "The new RAG assistant is fast and reliable. "
        "Contact me at mahendra@example.com or 555-123-4567."))
    print(f"summary:   {result.summary}")
    print(f"sentiment: {result.sentiment}")
    print(f"keywords:  {', '.join(result.keywords)}")
    print(f"redacted:  {result.redacted_text}")


if __name__ == "__main__":
    main()
