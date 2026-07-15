# Testing

## Current Tests

- Backend health endpoint test under `backend/tests`.
- Backend API contract tests for capabilities, request IDs, and 404 error envelopes.
- Backend session tests for create, list, get, update, and missing session behavior.
- Backend RAG scaffold tests for chunking, ingestion, retrieval, and knowledge API behavior.
- Backend multimodal tests for image, speech, and weather contracts.
- Backend conversation tests for message persistence and missing session behavior.
- Backend orchestrator tests for intent detection, prompt versioning, mock diagnosis, and guardrail rejection.
- Frontend production build verifies the diagnosis form, report view, and history integrations compile.

## Planned Testing

- Unit tests for services and utilities.
- API contract tests.
- Frontend component tests.
- End-to-end mobile workflow tests.
- RAG retrieval quality tests.
- Prompt injection and hallucination checks.
- RAGAS evaluation for faithfulness and relevance.

## Running Backend Tests

```bash
pytest backend/tests
```

From the `backend/` directory with the local virtual environment:

```bash
.venv\Scripts\python.exe -m pytest tests
```
