# Architecture Decisions

## ADR-001: Use Vite React TypeScript for Frontend

Vite provides fast local development and a lightweight setup suitable for hackathon delivery. TypeScript improves maintainability and safety.

## ADR-002: Use FastAPI for Backend

FastAPI supports async APIs, strong typing, Pydantic validation, and clear OpenAPI documentation.

## ADR-003: Keep AI Providers Behind Boundaries

LLM, embeddings, vision, speech, weather, and retrieval services will be replaceable through interfaces and configuration. This avoids coupling the product to one provider.

## ADR-004: Separate Business Data from Vector Data

Sessions, feedback, and settings belong in a relational database. Embeddings and retrieval indexes belong in dedicated vector/index storage.
