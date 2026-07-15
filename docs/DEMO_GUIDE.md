# Demo Guide

## Goal

Show Krishi Copilot as a mobile-first farming decision-support system, not a chatbot.

## Demo Setup

1. Start backend.
2. Ingest sample knowledge.
3. Start frontend.
4. Open the frontend on a mobile-sized browser viewport.

## Demo Flow

1. Home dashboard: show weather card, primary actions, suggestions, and bottom navigation.
2. Tap `Ask AI`.
3. Submit a text diagnosis:
   - Crop: `rice`
   - Location: `Demo farm`
   - Issue: `Rice leaves are yellow and there may be water stress`
4. Show structured diagnosis report:
   - detected issue
   - confidence
   - action plan
   - follow-up questions
   - sources
5. Submit feedback.
6. Open History and show the saved diagnosis session.
7. Optional live-flow checks:
   - Open `Scan Crop`, upload a JPEG/PNG/WebP crop image, and confirm image observations appear.
   - Open `Voice Assistant`, grant microphone permission, record a short note, and confirm the transcript fills the issue field.
   - Change language and confirm the workflow still completes.

## Talking Points

- Mock mode is deterministic for demo stability; live GenAI mode is enabled through `.env`.
- The architecture already separates LLM, vision, speech, weather, RAG, memory, and guardrails.
- Real GenAI Lab provider credentials are configured through `.env`, not committed files.
- The product is session/report-first, not chat-first.

## Known Demo Limits

- FAISS, production embeddings, authentication, rate limiting, and real weather API calls are not connected yet.
- Live model calls require `ENABLE_MOCK_AI=false` and a valid local GenAI key.
- The report is stored in browser session storage; session metadata and feedback are stored in SQLite.
