# Final Checklist

## Verified

- Backend tests pass.
- Frontend production build passes.
- Knowledge ingestion script runs.
- Frontend can create sessions and render mock diagnosis reports.
- Image uploads are accepted through `/api/v1/uploads`.
- Voice notes are uploaded and routed to speech transcription.
- Frontend production build passes with text, image, voice, and language flows.
- Feedback can be submitted from the report.
- History reads backend session metadata.

## Manual Checks

- Run backend at `http://localhost:8000`.
- Run frontend at `http://localhost:5173`.
- Visit `/api/v1/health`.
- Visit `/api/v1/capabilities`.
- Run sample diagnosis from the app.
- Test Scan Crop with a JPEG, PNG, or WebP image.
- Test Voice Assistant with microphone permission granted.
- Change language to Hindi or Bengali and confirm the selected language is sent through the workflow.
- Submit feedback.
- Open History tab.

## Live GenAI Mode

- Put `GENAI_API_KEY` only in `.env`.
- Set `ENABLE_MOCK_AI=false`.
- Confirm `GENAI_API_ENDPOINT`, `GENAI_CHAT_MODEL`, `GENAI_VISION_MODEL`, and `GENAI_SPEECH_MODEL`.
- Keep `GENAI_VERIFY_SSL=true` for production. If local Python cannot verify the internal GenAI Lab certificate, install the corporate CA certificate or temporarily use `GENAI_VERIFY_SSL=false` for local testing.
- Start backend after changing `.env`; settings are loaded at app startup.
- If live calls fail, check backend logs and confirm whether the provider expects OpenAI-compatible `/v1/chat/completions` and `/v1/audio/transcriptions`.

## Before Go Live

- Rotate any API key that has been pasted in chat or shared outside a secret manager.
- Avoid committing `.env`.
- Confirm `VITE_API_BASE_URL=http://localhost:8000/api/v1`.
- Run `backend/.venv/Scripts/python.exe scripts/ingest_knowledge.py` from the project root.
- Put the app behind HTTPS.
- Add authentication, rate limiting, and upload scanning before exposing it publicly.
- Move SQLite/uploads to production-grade managed storage if multiple users will use the app.
