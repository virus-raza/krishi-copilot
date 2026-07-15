from .provider import SpeechTranscriptionRequest, SpeechTranscriptionResult


class StubSpeechProvider:
    provider_name = "stub_speech"

    async def transcribe(self, request: SpeechTranscriptionRequest) -> SpeechTranscriptionResult:
        return SpeechTranscriptionResult(
            transcript="",
            detected_language=request.expected_language,
            confidence=0.0,
        )
