# Setup

## Prerequisites

- Node.js 20 or newer.
- Python 3.11 or newer.

## Frontend

```bash
cd krishi-copilot/frontend
npm install
npm run dev
```

Expected URL: `http://localhost:5173`

## Backend

```bash
cd krishi-copilot
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Health check: `http://localhost:8000/api/v1/health`

If your terminal is at the repository root, the equivalent command is:

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

## Knowledge Ingestion Scaffold

From the repository root:

```bash
python scripts/ingest_knowledge.py
```

This loads development JSON sources from `assets/knowledge` and writes the local scaffold index configured by `RAG_INDEX_PATH`.

## Environment

Copy `.env.example` to `.env` before adding provider credentials.
