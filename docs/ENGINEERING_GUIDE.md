# Engineering Guide

## Standards

- Keep modules small and focused.
- Prefer dependency injection for providers and services.
- Keep UI, business logic, AI logic, retrieval, and storage separate.
- Use environment variables for configurable values.
- Avoid hardcoded secrets, URLs, model names, thresholds, and ports.

## Milestone Rules

Each milestone must compile, run, be documented, and preserve architecture. If a milestone fails, fix the failure before moving forward.

## File Size Guidance

- React components should remain under 300 lines.
- Python modules should remain under 350 lines.
- Split files when responsibilities diverge.

## Current Scaffold

The current backend foundation includes infrastructure, configuration, request context, standard error contracts, health and capabilities APIs, provider protocols, session persistence, offline RAG scaffolding, media uploads, multimodal contracts, GenAI Lab-compatible chat/vision/speech adapters, conversation memory contracts, deterministic orchestrator structure, prompt scaffolding, guardrail scaffolding, and tests. Mock mode remains the default for reliable local development.
