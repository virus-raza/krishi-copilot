from pydantic import BaseModel, Field


class DiagnosisAnalyzeRequest(BaseModel):
    session_id: str | None = None
    language: str = Field(default="en", min_length=2, max_length=8)
    text: str | None = Field(default=None, max_length=2000)
    crop: str | None = Field(default=None, max_length=80)
    image_uri: str | None = Field(default=None, max_length=500)
    audio_uri: str | None = Field(default=None, max_length=500)
    location_name: str | None = Field(default=None, max_length=120)
    soil_info: str | None = Field(default=None, max_length=1000)
    weather_summary: str | None = Field(default=None, max_length=1000)


class ActionPlan(BaseModel):
    today: list[str] = Field(default_factory=list)
    next_three_days: list[str] = Field(default_factory=list)
    next_week: list[str] = Field(default_factory=list)
    prevention: list[str] = Field(default_factory=list)


class DiagnosisReport(BaseModel):
    crop: str | None = None
    detected_issue: str
    confidence: float
    severity: str
    explanation: str
    action_plan: ActionPlan
    organic_options: list[str] = Field(default_factory=list)
    low_cost_options: list[str] = Field(default_factory=list)
    preventive_measures: list[str] = Field(default_factory=list)
    follow_up_questions: list[str] = Field(default_factory=list)
    sources: list[dict] = Field(default_factory=list)


class DiagnosisAnalyzeResponse(BaseModel):
    status: str
    mode: str
    session_id: str | None
    language: str = "en"
    report: DiagnosisReport
    prompt_version: str
    guardrails: list[str] = Field(default_factory=list)
