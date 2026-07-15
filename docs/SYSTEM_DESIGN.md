# System Design

## Overview

Krishi Copilot is split into a React frontend and FastAPI backend. The backend is organized by capability boundaries rather than one large service. AI features are coordinated by an orchestrator that can run in deterministic mock mode or live GenAI mode.

## Frontend

- Vite + React + TypeScript.
- Tailwind CSS with shadcn/ui conventions.
- Mobile-first app shell.
- Reusable components under `frontend/src/components`.
- API access isolated under `frontend/src/services`.

## Backend

- FastAPI application under `backend/app`.
- Versioned REST API under `backend/app/api/v1`.
- Configuration under `backend/app/config`.
- Capability boundaries for RAG, LLM, vision, speech, weather, memory, guardrails, and evaluation.
- Request context middleware adds request IDs and response timing headers.
- Exception handlers return consistent user-safe error envelopes.
- Provider protocols define replaceable AI, weather, retrieval, memory, and guardrail boundaries.

## AI Request Flow

1. Validate input.
2. Detect language and intent.
3. Route through AI orchestrator.
4. Invoke required capability services.
5. Build unified context.
6. Retrieve agricultural evidence.
7. Generate structured response.
8. Validate schema, grounding, safety, and confidence.
9. Return report to frontend.

## Current RAG Scaffold

The current RAG layer is intentionally offline and deterministic. JSON knowledge documents are loaded from `assets/knowledge`, converted into token chunks, and stored in a local JSON index. A keyword retriever provides source-backed retrieval behavior for API and unit tests. This is not the final production RAG pipeline; future milestones will replace or extend the local index with embeddings, FAISS, BM25, metadata filtering, and re-ranking.

## Current Multimodal Layer

Vision and speech capabilities expose stable API contracts backed by deterministic mock providers by default and GenAI Lab-compatible providers when `ENABLE_MOCK_AI=false`. Uploads are accepted through a multipart endpoint and can be passed to vision or speech routes as `upload://...` references. Weather remains stubbed. Conversation messages can be stored against diagnosis sessions, giving later orchestrator work a place to read and write session context.

## Current Orchestrator

The AI orchestrator coordinates input guardrails, intent detection, local keyword retrieval, context building, prompt assembly, deterministic structured diagnosis generation, and response validation. In live mode, the configured chat model enriches the explanation while the response shape stays stable for the frontend.

## Current Frontend Integration

The frontend can create a diagnosis session, call the diagnosis orchestrator, mark the session completed, store the returned report in browser session storage, and render a structured diagnosis report. The History tab reads saved sessions from the backend. Image mode uploads a crop image and calls the vision endpoint. Voice mode records browser audio, uploads it, and calls the speech endpoint. The selected language is persisted locally and sent through the workflow.

## Data Separation

Business data such as sessions, history, feedback, and settings will live in a relational database. Vector indexes and embeddings will be stored separately. Uploaded files will be handled through a storage abstraction.

## Current Persistence Foundation

The MVP foundation uses SQLite through a small repository boundary. This keeps local setup simple while allowing the persistence layer to be replaced later with PostgreSQL and migrations. Diagnosis sessions can now be created, listed, retrieved, and updated as structured records. Feedback is persisted through API routes.
