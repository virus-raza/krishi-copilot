from pydantic import BaseModel, Field


class OrchestratorInput(BaseModel):
    session_id: str | None = None
    language: str = "en"
    text: str | None = None
    image_path: str | None = None
    audio_path: str | None = None
    metadata: dict[str, str] = Field(default_factory=dict)


class OrchestratorOutput(BaseModel):
    response_type: str
    confidence: float | None = None
    payload: dict = Field(default_factory=dict)
    sources: list[dict] = Field(default_factory=list)
    follow_up_questions: list[str] = Field(default_factory=list)
