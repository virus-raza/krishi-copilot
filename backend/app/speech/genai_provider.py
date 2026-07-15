from ..llm.genai_client import GenAIClient
from .provider import SpeechTranscriptionRequest, SpeechTranscriptionResult


class GenAISpeechProvider:
    provider_name = "genai_speech"

    def __init__(self, client: GenAIClient, model: str) -> None:
        self.client = client
        self.model = model

    async def transcribe(self, request: SpeechTranscriptionRequest) -> SpeechTranscriptionResult:
        data = await self.client.transcribe(self.model, request.audio_path)
        transcript = data.get("text") or data.get("transcript") or ""
        return SpeechTranscriptionResult(
            transcript=transcript,
            detected_language=data.get("language") or request.expected_language,
            confidence=None,
        )
