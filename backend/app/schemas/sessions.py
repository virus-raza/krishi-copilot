from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

SessionStatus = Literal["draft", "ready_for_analysis", "completed", "needs_clarification"]
InputType = Literal["text", "image", "voice", "mixed"]


class DiagnosisSessionCreate(BaseModel):
    language: str = Field(default="en", min_length=2, max_length=8)
    crop: str | None = Field(default=None, max_length=80)
    input_type: InputType = "text"
    query_text: str | None = Field(default=None, max_length=1000)
    image_uri: str | None = Field(default=None, max_length=500)
    audio_uri: str | None = Field(default=None, max_length=500)
    location_name: str | None = Field(default=None, max_length=120)


class DiagnosisSessionUpdate(BaseModel):
    crop: str | None = Field(default=None, max_length=80)
    status: SessionStatus | None = None
    query_text: str | None = Field(default=None, max_length=1000)
    location_name: str | None = Field(default=None, max_length=120)


class DiagnosisSessionResponse(BaseModel):
    id: str
    language: str
    crop: str | None
    status: SessionStatus
    input_type: InputType
    query_text: str | None
    image_uri: str | None
    audio_uri: str | None
    location_name: str | None
    confidence: float | None
    created_at: datetime
    updated_at: datetime


class DiagnosisSessionListResponse(BaseModel):
    items: list[DiagnosisSessionResponse]
    total: int
