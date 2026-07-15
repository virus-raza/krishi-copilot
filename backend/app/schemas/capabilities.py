from pydantic import BaseModel


class CapabilityResponse(BaseModel):
    supported_languages: list[str]
    supported_modalities: list[str]
    planned_features: list[str]
    enabled_features: list[str]
    ai_mode: str
    live_models_configured: bool
