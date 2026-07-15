# API Contract

Base path: `/api/v1`

## Health

`GET /health`

Response:

```json
{
  "status": "ok",
  "service": "krishi-copilot-backend",
  "version": "0.1.0"
}
```

Response headers:

- `X-Request-ID`: generated or echoed request identifier.
- `X-Response-Time-ms`: backend processing time in milliseconds.

## Capabilities

`GET /capabilities`

Response:

```json
{
  "supported_languages": ["en", "hi", "bn"],
  "supported_modalities": ["text", "voice", "image"],
  "planned_features": [
    "diagnosis_sessions",
    "rag_recommendations",
    "vision_analysis",
    "speech_transcription",
    "weather_context",
    "feedback_collection"
  ],
  "enabled_features": ["health", "capability_contracts"]
}
```

## Error Format

All API errors should use this envelope:

```json
{
  "error": {
    "code": "HTTP_404",
    "message": "The requested resource was not found.",
    "details": {}
  },
  "request_id": "request-id"
}
```

Validation failures use `VALIDATION_ERROR`. Unexpected failures use `INTERNAL_SERVER_ERROR` with a user-safe message.

## Diagnosis Sessions

These endpoints persist session scaffolding only. They do not run AI analysis, RAG, vision, speech, or recommendations yet.

`POST /sessions`

Request:

```json
{
  "language": "en",
  "crop": "Rice",
  "input_type": "text",
  "query_text": "Leaves are turning yellow",
  "image_uri": null,
  "audio_uri": null,
  "location_name": "Demo farm"
}
```

Response: `201 Created`

```json
{
  "id": "session-id",
  "language": "en",
  "crop": "Rice",
  "status": "ready_for_analysis",
  "input_type": "text",
  "query_text": "Leaves are turning yellow",
  "image_uri": null,
  "audio_uri": null,
  "location_name": "Demo farm",
  "confidence": null,
  "created_at": "2026-07-14T00:00:00Z",
  "updated_at": "2026-07-14T00:00:00Z"
}
```

`GET /sessions`

Returns paginated session records:

```json
{
  "items": [],
  "total": 0
}
```

Query parameters:

- `limit`: 1 to 100, default 20.
- `offset`: 0 or higher, default 0.

`GET /sessions/{session_id}`

Returns one session or `SESSION_NOT_FOUND`.

`PATCH /sessions/{session_id}`

Updates editable metadata fields: `crop`, `status`, `query_text`, and `location_name`.

## Knowledge And Retrieval Scaffold

These endpoints are development scaffolding only. They do not call embedding models, FAISS, LLMs, or production RAG pipelines yet.

`GET /knowledge/status`

Returns local index status:

```json
{
  "index_path": "backend/storage/rag/local_knowledge_index.json",
  "document_count": 2,
  "chunk_count": 2,
  "updated_at": "2026-07-14T00:00:00Z"
}
```

`POST /knowledge/ingest`

Loads JSON knowledge documents from `KNOWLEDGE_SOURCE_DIR`, chunks them, and writes a local JSON index to `RAG_INDEX_PATH`.

`GET /knowledge/search?query=rice%20yellowing&top_k=5`

Runs deterministic keyword retrieval over the local JSON index and returns source-backed chunks.

## Upload Contract

`POST /uploads`

Accepts multipart form data with a `file` field. Supported types are controlled by `ALLOWED_IMAGE_TYPES` and `ALLOWED_AUDIO_TYPES`.

Response:

```json
{
  "uri": "upload://generated-file-name.jpg",
  "path": "absolute-local-upload-path",
  "content_type": "image/jpeg",
  "size_bytes": 1200
}
```

Unsupported media returns `UNSUPPORTED_MEDIA_TYPE`. Oversized files return `UPLOAD_TOO_LARGE`.

## Vision Contract

`POST /vision/analyze`

Request:

```json
{
  "image": {
    "uri": "uploads/demo-rice.jpg",
    "content_type": "image/jpeg",
    "size_bytes": 1200
  },
  "language": "en",
  "crop_hint": "rice"
}
```

Returns a structured stub response from `stub_vision`. Unsupported image types return `UNSUPPORTED_IMAGE_TYPE`.

When `ENABLE_MOCK_AI=false` and `GENAI_API_KEY` is configured, this route uses the GenAI vision provider. It accepts direct local paths, `file://` paths, and `upload://...` references returned by `/uploads`.

## Speech Contract

`POST /speech/transcribe`

Request:

```json
{
  "audio": {
    "uri": "uploads/demo.webm",
    "content_type": "audio/webm",
    "size_bytes": 2048
  },
  "expected_language": "bn"
}
```

Returns a structured stub response from `stub_speech`. Unsupported audio types return `UNSUPPORTED_AUDIO_TYPE`.

When `ENABLE_MOCK_AI=false` and `GENAI_API_KEY` is configured, this route uses the GenAI speech provider. Browser-recorded WebM audio is supported when `audio/webm` remains in `ALLOWED_AUDIO_TYPES`.

## Weather Contract

`POST /weather/context`

Request:

```json
{
  "latitude": 22.57,
  "longitude": 88.36,
  "location_name": "Kolkata demo farm"
}
```

Returns normalized weather context from `stub_weather`.

## Conversation Memory Contract

`POST /sessions/{session_id}/conversation/messages`

Adds a user, assistant, or system message to an existing diagnosis session.

`GET /sessions/{session_id}/conversation`

Returns saved conversation messages for the diagnosis session.

## Diagnosis Orchestrator Scaffold

`POST /diagnosis/analyze`

This endpoint runs the orchestrator. It performs simple input guardrails, intent detection, local keyword retrieval, prompt assembly, and deterministic structured report generation. When `ENABLE_MOCK_AI=false` and `GENAI_API_KEY` is configured, the configured chat model enriches the explanation while the deterministic structure remains in place.

Request:

```json
{
  "session_id": "optional-session-id",
  "language": "en",
  "text": "Rice leaves are yellow and there may be water stress",
  "crop": "rice",
  "image_uri": null,
  "audio_uri": null,
  "location_name": "Demo farm"
}
```

Response:

```json
{
  "status": "mocked",
  "mode": "deterministic_orchestrator_scaffold",
  "session_id": "optional-session-id",
  "report": {
    "crop": "rice",
    "detected_issue": "Possible leaf yellowing stress",
    "confidence": 0.52,
    "severity": "medium",
    "explanation": "Mock source-grounded explanation.",
    "action_plan": {
      "today": [],
      "next_three_days": [],
      "next_week": [],
      "prevention": []
    },
    "organic_options": [],
    "low_cost_options": [],
    "preventive_measures": [],
    "follow_up_questions": [],
    "sources": []
  },
  "prompt_version": "diagnosis-v0.1",
  "guardrails": ["input_passed", "response_passed"]
}
```

Prompt-injection-like requests return `ORCHESTRATION_INPUT_REJECTED`.

## Current Frontend Flow

The mobile frontend currently uses:

1. `POST /sessions`
2. `POST /diagnosis/analyze`
3. `PATCH /sessions/{session_id}`
4. `GET /sessions`

The structured diagnosis report returned by `/diagnosis/analyze` is rendered immediately and kept in browser session storage for the current browser session.

## Feedback

`POST /sessions/{session_id}/feedback`

Request:

```json
{
  "rating": "useful",
  "comment": "Clear next steps"
}
```

`GET /sessions/{session_id}/feedback`

Returns submitted feedback for a diagnosis session.

## Future API Areas

- Diagnosis sessions.
- Image upload.
- Voice transcription.
- Text question handling.
- Feedback.
- History.
- Production embeddings, FAISS, BM25, re-ranking, and RAG evaluation.
- Real vision model integration.
- Real Whisper speech transcription.
- Real weather provider integration.
- Real LLM-backed diagnosis generation.
- Production prompt management and evaluation.
- Evaluation.

All future APIs should use request validation, structured responses, request IDs, and consistent error contracts.
