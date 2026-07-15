from pydantic import BaseModel, Field

from ..speech.provider import SpeechTranscriptionResult
from ..vision.provider import VisionAnalysisResult
from ..weather.provider import WeatherContext


class MediaReference(BaseModel):
    uri: str = Field(min_length=1, max_length=500)
    content_type: str = Field(min_length=3, max_length=120)
    size_bytes: int | None = Field(default=None, ge=0)


class VisionAnalysisCreate(BaseModel):
    image: MediaReference
    language: str = Field(default="en", min_length=2, max_length=8)
    crop_hint: str | None = Field(default=None, max_length=80)


class VisionAnalysisResponse(BaseModel):
    status: str
    provider: str
    result: VisionAnalysisResult
    message: str


class SpeechTranscriptionCreate(BaseModel):
    audio: MediaReference
    expected_language: str | None = Field(default=None, min_length=2, max_length=8)


class SpeechTranscriptionResponse(BaseModel):
    status: str
    provider: str
    result: SpeechTranscriptionResult
    message: str


class WeatherContextRequest(BaseModel):
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    location_name: str | None = Field(default=None, max_length=120)


class WeatherContextResponse(BaseModel):
    status: str
    provider: str
    result: WeatherContext
    message: str
