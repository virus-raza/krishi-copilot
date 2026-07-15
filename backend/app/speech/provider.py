from typing import Protocol

from pydantic import BaseModel, Field


class SpeechTranscriptionRequest(BaseModel):
    audio_path: str
    expected_language: str | None = None
    metadata: dict[str, str] = Field(default_factory=dict)


class SpeechTranscriptionResult(BaseModel):
    transcript: str
    detected_language: str | None = None
    confidence: float | None = None


class SpeechProvider(Protocol):
    async def transcribe(self, request: SpeechTranscriptionRequest) -> SpeechTranscriptionResult:
        """Convert speech input into normalized text."""
