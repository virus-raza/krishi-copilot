# Known Limitations

- Live GenAI chat, vision, and speech adapters are implemented, but the exact GenAI Lab API contract must be validated in the target environment before production launch.
- RAG uses a local JSON index and keyword matching only.
- Production embeddings and FAISS indexing are not implemented.
- Weather integration is still stubbed.
- Database persistence currently covers session metadata, conversation messages, and feedback; full diagnosis report persistence is still browser session storage.
- Authentication, user accounts, role-based authorization, quota enforcement, and rate limiting are not implemented.
- Embeddings, FAISS, BM25, hybrid retrieval, and re-ranking are not implemented yet.
- Vision and speech use mock providers by default and live providers only when `ENABLE_MOCK_AI=false` plus GenAI credentials are configured.
- Conversation memory stores messages, but no summarization or orchestrator use exists yet.
- Diagnosis analysis keeps a deterministic report structure; live LLM mode currently enriches the explanation field rather than returning fully model-authored structured JSON.
- Guardrails are simple rule-based scaffolding only.
- Feedback is stored, but there is no analytics dashboard yet.
- Voice recording depends on browser `MediaRecorder`, microphone permission, and HTTPS outside localhost.
- Docker files exist for local composition, but production deployment hardening is still required.
