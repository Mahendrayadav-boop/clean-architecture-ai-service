# Clean Architecture AI Service

> A provider-agnostic AI text-analysis service: domain rules, use cases, ports, and adapters — FastAPI-ready.

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-pytest-brightgreen)](#running-tests)

## Overview

A reference implementation of clean architecture for AI services. The domain owns validation and PII-redaction rules, the application layer orchestrates one use case (`AnalyzeText`) over provider/repository **ports**, and infrastructure supplies adapters: a deterministic rule-based provider for offline development and tests, ready to swap for Azure OpenAI. A lazy FastAPI factory exposes the same use case over HTTP without polluting the core.

This project runs **fully offline with no API keys**: a deterministic fake/mock
LLM provider is the default, and real providers plug in behind the same port
(interface) without touching the domain or application layers.

## Architecture

```mermaid
flowchart LR
    C[CLI / FastAPI] --> U[AnalyzeText use case]
    U --> D[Domain: validation + PII redaction]
    U --> P[AI provider port]
    U --> R[Repository port]
    P -.-> F[Rule-based fake / Azure OpenAI]
    R -.-> M[In-memory / Postgres]
```

The codebase follows **clean architecture**:

| Layer | Responsibility | Depends on |
|---|---|---|
| `domain` | Entities, value objects, core rules | nothing |
| `application` | Use cases / orchestration, ports (interfaces) | domain |
| `infrastructure` | Adapters: fake LLM, stores, tools | domain, application ports |
| `interfaces` | CLI entry point (composition root) | all layers |

Dependencies point inward only. Swapping the fake LLM for Azure OpenAI,
OpenAI, or a local model means writing one new adapter in `infrastructure`.

## Features

- Strict layering: domain → application → infrastructure → interfaces
- PII redaction guardrail (email/phone) before analysis or storage
- Input validation with typed domain errors (HTTP 422 at the edge)
- Deterministic offline provider — tests need no API keys or network
- Optional FastAPI app factory with `/analyze` and `/health`

## Tech Stack

- Python 3.11+
- FastAPI + Uvicorn + Pydantic (HTTP interface)
- pytest for tests
- Ports ready for Azure OpenAI + Postgres/Cosmos DB

## Quickstart

```bash
git clone https://github.com/Mahendrayadav-boop/clean-architecture-ai-service.git
cd clean-architecture-ai-service
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run the demo (no API key needed)
PYTHONPATH=src python -m ai_service.interfaces
```

## Running Tests

```bash
PYTHONPATH=src python -m pytest -q
```

## Project Structure

```
clean-architecture-ai-service/
├── src/ai_service/
│   ├── domain.py          # Entities, validation, PII redaction
│   ├── application.py     # AnalyzeText use case + ports
│   ├── infrastructure.py  # Rule-based provider, in-memory repo
│   └── interfaces.py      # CLI + FastAPI factory
├── tests/test_service.py
├── requirements.txt
└── README.md
```

## Design Decisions

- **Redact before you process** — PII never reaches the provider or the database.
- **Lazy web imports** — core logic and tests run without FastAPI installed.
- **Ports over SDKs** — vendor SDKs live in adapters; use cases stay framework-free and testable.

## Roadmap

- [ ] Azure OpenAI provider adapter with retries/timeouts
- [ ] Postgres repository + migrations
- [ ] Auth (API keys / Entra ID) and rate limiting
- [ ] Dockerfile + Azure Container Apps deploy

## Author

**Mahendra Yadav** — AI Engineer (GenAI & RAG Systems, Production ML, Azure · AWS)
Website: https://mahendra-yadav-ai.netlify.app

## License

MIT — see [LICENSE](LICENSE).
