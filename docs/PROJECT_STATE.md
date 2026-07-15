# Project State

## Current Milestone

Post-Milestone 9: live provider wiring, media upload wiring, and production-readiness hardening.

## Completed

- Repository scaffold initialized.
- Frontend configured with Vite, React, TypeScript, Tailwind, and shadcn/ui conventions.
- Backend configured with FastAPI, settings, logging, model registry config, and health endpoint.
- Documentation created with initial meaningful content.
- Mobile-first app shell added.
- Bottom navigation added for Home, History, Ask AI, Insights, and Profile.
- Home dashboard scaffold added with weather context, primary actions, metrics, tip, suggestions, and recent diagnosis empty state.
- Reusable frontend components added for action cards, weather card, metric tiles, section headers, prompt chips, empty states, loading states, and confidence badges.
- Backend request context middleware added with `X-Request-ID` and response timing headers.
- Standard API error envelope added for application, validation, HTTP, and unexpected errors.
- Capabilities endpoint added to describe supported languages, modalities, planned features, and currently enabled contracts.
- Configuration expanded for API prefix, request ID header, upload media types, and feature flags.
- Provider and service contracts added for LLM, vision, speech, weather, RAG retrieval, memory, guardrails, and orchestrator IO.
- Backend tests expanded to cover health, capabilities, request ID echoing, and 404 error format.
- SQLite persistence gateway added using Python standard library SQLite.
- Diagnosis session schemas, repository, and API routes added.
- Session endpoints added for create, list, get, and metadata update.
- Feedback table schema added for future feedback workflows.
- Session tests added with isolated local test databases.
- Knowledge document and metadata schemas added.
- Tokenizer and deterministic chunker added.
- JSON knowledge source loader added.
- Local JSON index boundary added as a stand-in for future FAISS/BM25 storage.
- Keyword retriever added for offline source-backed retrieval tests.
- Knowledge API routes added for status, ingest, and search.
- Sample development knowledge sources added under `assets/knowledge`.
- Ingestion script added at `scripts/ingest_knowledge.py`.
- RAG scaffold tests added for chunking, ingestion, retrieval, and API behavior.
- Stub vision provider added behind the vision provider contract.
- Stub speech provider added behind the speech provider contract.
- Stub weather provider added behind the weather provider contract.
- Conversation message schema, repository, table, and API routes added.
- In-memory memory store scaffold added.
- Multimodal routes added for image analysis, speech transcription, and weather context.
- Tests added for multimodal contracts and conversation message lifecycle.
- Intent detector scaffold added.
- Context builder scaffold added.
- Prompt builder added with versioned `diagnosis.md` prompt.
- Simple input and response guardrail workflow added.
- Mock diagnosis generator added for deterministic report responses.
- AI orchestrator service added to coordinate intent, retrieval, prompt assembly, guardrails, and mock generation.
- Diagnosis analysis API added at `/api/v1/diagnosis/analyze`.
- Orchestrator tests added for intent, prompt versioning, mock diagnosis, and guardrail rejection.
- Frontend API client expanded with POST and PATCH helpers.
- Frontend diagnosis/session TypeScript contracts added.
- Ask AI page replaced with a working diagnosis form.
- Home action cards now navigate to text, image-placeholder, and voice-placeholder diagnosis modes.
- Suggested prompt chips now prefill the diagnosis form.
- Frontend calls session creation, mock diagnosis analysis, and session completion APIs.
- Diagnosis report page added with confidence, severity, action plan, options, follow-up questions, sources, and feedback placeholder.
- History page now loads saved sessions from the backend.
- Feedback repository and API routes added.
- Frontend feedback panel now submits feedback to the backend.
- Demo guide, final checklist, and smoke check script added.
- GenAI Lab-compatible chat, vision, and speech provider adapters added.
- Live provider mode can be enabled with `ENABLE_MOCK_AI=false` and local `.env` credentials.
- Multipart upload endpoint added for image and audio files.
- Image diagnosis flow now uploads media and calls the vision endpoint.
- Voice assistant flow now records browser audio, uploads it, and calls the speech transcription endpoint.
- Language selection is persisted locally and sent through diagnosis, vision, and speech requests.
- Upload endpoint tests added.

## Not Implemented Yet

- Production embeddings and FAISS indexing.
- Weather provider integration.
- Real weather provider integration.
- Full model-authored structured diagnosis JSON.
- Production prompt evaluation and response validation.
- Full report persistence beyond browser session storage.
- Authentication, authorization, quota enforcement, and rate limiting.
- Production database/blob storage migration.
- Provider contract validation against the real GenAI Lab deployment.

## Next Milestone

All planned scaffold/demo milestones are complete. Remaining work is production hardening, provider validation, deployment, and real user acceptance testing.
