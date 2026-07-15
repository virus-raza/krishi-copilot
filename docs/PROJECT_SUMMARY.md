# Project Summary

Krishi Copilot is a mobile-first farming decision-support system. It will help farmers diagnose crop issues using image, voice, text, weather context, agricultural knowledge, and conversation memory.

## Architecture

The frontend is a Vite React TypeScript app with Tailwind and shadcn/ui conventions. The backend is a FastAPI app with capability-based modules. AI capabilities are coordinated by an orchestrator instead of sending all requests directly to an LLM.

## AI Pipeline

Requests pass through validation, intent detection, orchestration, context building, retrieval, prompt assembly, optional live LLM generation, and response validation. Mock mode remains available for deterministic local demos.

## Current State

The planned scaffold/demo milestones are complete. The frontend has a mobile-first app shell, bottom navigation, dashboard scaffold, reusable UI components, working text/image/voice diagnosis form, structured report rendering, backend-backed session history, feedback submission, and language selection. The backend has request IDs, standard error envelopes, capabilities discovery, expanded configuration, provider contracts, SQLite session persistence, feedback persistence, offline knowledge ingestion scaffolding, keyword retrieval scaffolding, media uploads, mock and GenAI Lab-compatible multimodal providers, conversation message persistence, deterministic diagnosis structure, optional live LLM explanation enrichment, and API tests. Production embeddings, FAISS, weather provider calls, authentication, rate limiting, and managed deployment hardening remain.

## Deployment Strategy

Local development is supported first. Docker and Azure deployment instructions are documented for future milestones.
