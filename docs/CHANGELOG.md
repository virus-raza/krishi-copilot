# Changelog

## 0.9.0 - Final Demo Readiness

- Added backend feedback repository and session-scoped feedback APIs.
- Added frontend feedback submission from diagnosis reports.
- Added backend feedback tests.
- Added final demo guide and checklist.
- Added smoke check script.
- Completed final backend and frontend verification.

## 0.8.0 - Frontend Diagnosis Integration

- Expanded frontend API client with POST and PATCH helpers.
- Added frontend diagnosis and session TypeScript contracts.
- Replaced Ask AI placeholder with a working diagnosis form.
- Wired Home action cards and suggested prompt chips into diagnosis modes.
- Connected frontend to session creation, mock diagnosis analysis, and session status updates.
- Added structured diagnosis report rendering.
- Added backend-backed History page.
- Added feedback placeholder in diagnosis reports.

## 0.7.0 - AI Orchestrator Scaffold

- Added intent detector scaffold.
- Added context builder scaffold.
- Added prompt builder with versioned diagnosis prompt.
- Added simple guardrail validator.
- Added diagnosis response validator.
- Added deterministic mock diagnosis generator.
- Added AI orchestrator service coordinating intent, retrieval, prompt assembly, guardrails, and mock generation.
- Added `/api/v1/diagnosis/analyze`.
- Added orchestrator tests.

## 0.6.0 - Multimodal And Memory Scaffolding

- Added multimodal request and response schemas.
- Added stub providers for vision, speech, and weather.
- Added image analysis, speech transcription, and weather context API contracts.
- Added conversation message schemas, repository, table, and session-scoped routes.
- Added in-memory memory store scaffold.
- Added tests for multimodal contract behavior and conversation lifecycle.

## 0.5.0 - RAG Scaffolding

- Added knowledge document, metadata, chunk, index stats, and search schemas.
- Added tokenizer and deterministic text chunker.
- Added JSON knowledge source loader.
- Added local JSON knowledge index as a development stand-in for future FAISS/BM25 storage.
- Added keyword retriever scaffold for offline source-backed retrieval tests.
- Added knowledge API endpoints for status, ingest, and search.
- Added sample development knowledge sources.
- Added `scripts/ingest_knowledge.py`.
- Added tests for chunking, ingestion, retrieval, and knowledge APIs.

## 0.4.0 - Session Persistence Foundation

- Added SQLite database initialization using Python standard library SQLite.
- Added diagnosis session table and future feedback table.
- Added session schemas for create, update, list, and response contracts.
- Added session repository with create, list, get, and update operations.
- Added `/api/v1/sessions` endpoints for session scaffolding.
- Added isolated backend tests for session persistence contracts.
- Added test database ignore rules.

## 0.3.0 - Backend Foundation Expansion

- Added request context middleware with request IDs and response timing.
- Added standard API error envelope and exception handlers.
- Added capabilities endpoint.
- Expanded environment configuration for API prefix, request ID header, upload media types, auth flag, and mock AI flag.
- Added provider contracts for LLM, vision, speech, weather, retrieval, memory, and guardrails.
- Added orchestrator input/output contracts.
- Added backend tests for health, capabilities, request IDs, and 404 error format.

## 0.2.0 - Frontend Foundation

- Added mobile-first app shell.
- Added bottom navigation with five primary tabs.
- Replaced the scaffold verification page with a product dashboard foundation.
- Added dashboard components for weather, actions, metrics, tips, prompt chips, and empty states.
- Added placeholder pages for History, Ask AI, Insights, and Profile.
- Added reusable confidence and loading UI primitives.
- Verified frontend production build.

## 0.1.0 - Foundation

- Initialized project structure.
- Added Vite React TypeScript frontend scaffold.
- Added Tailwind and shadcn/ui configuration.
- Added FastAPI backend scaffold.
- Added health endpoint.
- Added model configuration registry.
- Added documentation set.
