# Krishi Copilot

Krishi Copilot is a mobile-first AI farming companion for crop diagnosis and contextual recommendations. The product is designed as a decision-support system, not a chatbot. Each future diagnosis will become a structured session with image, voice or text input, weather context, retrieved agricultural evidence, confidence, action plan, citations, history, and feedback.

## Current Status

This repository now contains a working MVP candidate for local validation: mobile app shell, text/image/voice diagnosis entry, language selection, FastAPI request/error contracts, SQLite-backed diagnosis sessions, conversation and feedback persistence, local knowledge ingestion/search, structured report UI, backend-backed history, file upload handling, and GenAI Lab-compatible adapters for chat, vision, and speech. Mock AI remains the default for stable offline development; set `ENABLE_MOCK_AI=false` with provider credentials to exercise live model calls.

## Planned MVP Features

- Mobile-first responsive web application
- English, Hindi, and Bengali support
- Text, voice, and image input
- AI-assisted crop diagnosis
- RAG-backed recommendations with citations
- Diagnosis history and feedback
- Explainable reports with confidence and next steps

## Architecture

- Frontend: Vite, React, TypeScript, Tailwind CSS, shadcn/ui conventions
- Backend: FastAPI with capability-oriented modules
- AI layer: provider abstractions for LLM, embeddings, vision, speech, guardrails, and retrieval
- Storage: relational business data separated from vector indexes and file uploads
- Documentation: living docs under `docs/`

## Running Locally

Install frontend dependencies:

```bash
cd frontend
npm install
npm run dev
```

Install backend dependencies:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

From the repository root, convenience scripts are also available after installing frontend dependencies:

```bash
npm run dev:frontend
npm run dev:backend
```

If you run Uvicorn from the repository root instead of `backend/`, use:

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend checks:

- Health: `http://localhost:8000/api/v1/health`
- Capabilities: `http://localhost:8000/api/v1/capabilities`
- Sessions: `http://localhost:8000/api/v1/sessions`
- Knowledge status: `http://localhost:8000/api/v1/knowledge/status`
- Knowledge search: `http://localhost:8000/api/v1/knowledge/search?query=rice%20yellowing`
- Vision contract: `http://localhost:8000/api/v1/vision/analyze`
- Speech contract: `http://localhost:8000/api/v1/speech/transcribe`
- Uploads: `http://localhost:8000/api/v1/uploads`
- Weather contract: `http://localhost:8000/api/v1/weather/context`
- Diagnosis scaffold: `http://localhost:8000/api/v1/diagnosis/analyze`

## Demo

See `docs/DEMO_GUIDE.md` and `docs/FINAL_CHECKLIST.md` for the final local demo flow.

## Environment

Copy `.env.example` to `.env` and fill in provider credentials. Do not commit secrets.

For live GenAI mode:

```bash
ENABLE_MOCK_AI=false
GENAI_API_ENDPOINT=https://genailab.tcs.in/
GENAI_API_KEY=your-local-key-only
GENAI_CHAT_MODEL=azure/genailab-maas-gpt-4.1
GENAI_VISION_MODEL=azure_ai/genailab-maas-Llama-3.2-90B-Vision-Instruct
GENAI_SPEECH_MODEL=azure/genailab-maas-whisper
GENAI_VERIFY_SSL=true
```

Voice recording requires a browser that supports `MediaRecorder` and microphone permission. It works on `localhost`; deployed environments should use HTTPS.

If Python cannot verify the internal GenAI Lab certificate chain on a local workstation, install the corporate root CA certificate. For a short local-only workaround, set `GENAI_VERIFY_SSL=false` in `.env` and restart the backend.

Weather context uses Open-Meteo by default and does not require an API key:

```bash
WEATHER_PROVIDER=open_meteo
WEATHER_API_KEY=
WEATHER_API_ENDPOINT=https://api.open-meteo.com
WEATHER_GEOCODING_ENDPOINT=https://geocoding-api.open-meteo.com
WEATHER_VERIFY_SSL=true
```

For local corporate TLS issues, use `WEATHER_VERIFY_SSL=false` temporarily and keep it true for production.

## Documentation

Start with:

- `docs/PROJECT_SUMMARY.md`
- `docs/SYSTEM_DESIGN.md`
- `docs/API_CONTRACT.md`
- `docs/SETUP.md`
- `docs/PROJECT_STATE.md`
- `docs/DATA_AND_MODEL_INTEGRATION.md`

## Roadmap

1. Project foundation
2. Frontend foundation and design system
3. Backend foundation and health APIs
4. Session management
5. Document ingestion and retrieval
6. Vision, voice, weather, and memory services
7. AI orchestrator and guardrails
8. Frontend diagnosis workflow
9. Testing, evaluation, optimization, and demo preparation
