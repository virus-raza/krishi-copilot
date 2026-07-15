from typing import Protocol

from pydantic import BaseModel, Field


class VisionAnalysisRequest(BaseModel):
    image_path: str
    language: str = "en"
    metadata: dict[str, str] = Field(default_factory=dict)


class VisionAnalysisResult(BaseModel):
    crop: str | None = None
    visible_symptoms: list[str] = Field(default_factory=list)
    possible_issues: list[str] = Field(default_factory=list)
    confidence: float | None = None


class VisionProvider(Protocol):
    async def analyze(self, request: VisionAnalysisRequest) -> VisionAnalysisResult:
        """Return structured visual observations only."""
