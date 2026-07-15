# Code Summary

## Root

- `README.md`: project overview and local startup commands.
- `.env.example`: environment variable template.
- `requirements.txt`: backend Python dependencies.
- `package.json`: root convenience scripts.

## Frontend

- `frontend/src/main.tsx`: React entry point.
- `frontend/src/App.tsx`: app root.
- `frontend/src/router`: route definitions.
- `frontend/src/layouts`: mobile application shell.
- `frontend/src/pages`: route-level pages.
- `frontend/src/pages/AskPage.tsx`: diagnosis form connected to backend mock orchestrator.
- `frontend/src/pages/DiagnosisResultPage.tsx`: structured diagnosis report view.
- `frontend/src/pages/HistoryPage.tsx`: backend-backed session history.
- `frontend/src/components/navigation`: bottom navigation.
- `frontend/src/components/dashboard`: home dashboard building blocks.
- `frontend/src/components/diagnosis`: report, action timeline, and source rendering components.
- `frontend/src/components/diagnosis/FeedbackPanel.tsx`: report feedback submission.
- `frontend/src/components/feedback`: empty and loading states.
- `frontend/src/components/layout`: page and section headers.
- `frontend/src/components/ui`: shadcn/ui-style primitives, variants, and small reusable controls.
- `frontend/src/services`: API client boundary.
- `frontend/src/services/diagnosisService.ts`: session and diagnosis API calls.
- `frontend/src/services/reportStorage.ts`: browser-session storage for mock diagnosis reports.
- `frontend/src/config`: frontend environment configuration.
- `frontend/src/types/diagnosis.ts`: frontend contracts for session and diagnosis responses.

## Backend

- `backend/app/main.py`: FastAPI app factory.
- `backend/app/api/v1`: versioned routes.
- `backend/app/config`: settings and model registry.
- `backend/app/core`: logging, application exceptions, and error handlers.
- `backend/app/database`: SQLite gateway and schema initialization.
- `backend/app/middleware`: request context middleware for request IDs and response timing.
- `backend/app/schemas`: health, capabilities, error, and session response contracts.
- `backend/app/repositories`: persistence repositories, including diagnosis session storage.
- `backend/app/repositories/feedback_repository.py`: feedback persistence.
- `backend/app/llm`: LLM provider protocol and request/response models.
- `backend/app/vision`: vision provider protocol and structured observation models.
- `backend/app/speech`: speech provider protocol and transcription models.
- `backend/app/weather`: weather provider protocol and normalized weather context.
- `backend/app/vision/stub_provider.py`: deterministic placeholder vision provider.
- `backend/app/speech/stub_provider.py`: deterministic placeholder speech provider.
- `backend/app/weather/stub_provider.py`: deterministic placeholder weather provider.
- `backend/app/rag`: retrieval protocol, tokenizer, chunker, JSON source loader, local index, ingestion service, and keyword retriever scaffold.
- `backend/app/memory`: session memory protocol.
- `backend/app/memory/in_memory_store.py`: local in-memory memory store scaffold.
- `backend/app/guardrails`: input and response validation protocol.
- `backend/app/services`: orchestrator input/output contracts.
- `backend/app/services/ai_orchestrator.py`: deterministic orchestrator scaffold.
- `backend/app/services/intent.py`: rule-based intent detector scaffold.
- `backend/app/services/context_builder.py`: unified context builder scaffold.
- `backend/app/services/prompt_builder.py`: prompt file loader and assembler.
- `backend/app/services/mock_diagnosis.py`: deterministic mock diagnosis generator.
- `backend/app/services/response_validator.py`: diagnosis response validation scaffold.
- `backend/app/prompts/diagnosis.md`: versioned diagnosis prompt template.

## Tests

- `backend/tests/test_health.py`: verifies the health endpoint.
- `backend/tests/test_api_contracts.py`: verifies capabilities, request ID echoing, and error envelopes.
- `backend/tests/test_sessions.py`: verifies session create, list, get, update, and not-found behavior.
- `backend/tests/test_knowledge.py`: verifies chunking, ingestion, retrieval, and knowledge API contracts.
- `backend/tests/test_multimodal.py`: verifies vision, speech, and weather stub contracts.
- `backend/tests/test_conversation.py`: verifies conversation message persistence and session checks.
- `backend/tests/test_orchestrator.py`: verifies intent detection, prompt versioning, mock diagnosis, and guardrail rejection.
- `backend/tests/test_feedback.py`: verifies feedback creation, listing, and session checks.

## Assets And Scripts

- `assets/knowledge/sample_crop_health.json`: development-only sample knowledge sources.
- `scripts/ingest_knowledge.py`: local ingestion entry point for the JSON index scaffold.
- `scripts/smoke_check.ps1`: local final verification helper.
