from fastapi import APIRouter, Depends

from ...config.settings import Settings, get_settings
from ...schemas.capabilities import CapabilityResponse

router = APIRouter()


@router.get("/capabilities", response_model=CapabilityResponse)
async def get_capabilities(settings: Settings = Depends(get_settings)) -> CapabilityResponse:
    live_models_configured = bool(settings.genai_api_key and not settings.enable_mock_ai)
    return CapabilityResponse(
        supported_languages=["en", "hi", "bn"],
        supported_modalities=["text", "voice", "image"],
        enabled_features=[
            "health",
            "capability_contracts",
            "session_persistence_contracts",
            "rag_scaffolding",
            "vision_contracts",
            "speech_contracts",
            "weather_contracts",
            "conversation_memory_contracts",
            "ai_orchestrator_scaffold",
            "live_genai" if live_models_configured else "mock_diagnosis",
            "feedback_collection",
        ],
        planned_features=[
            "diagnosis_sessions",
            "rag_recommendations",
            "vision_analysis",
            "speech_transcription",
            "weather_context",
            "feedback_collection",
        ],
        ai_mode="live_genai" if live_models_configured else "mock",
        live_models_configured=live_models_configured,
    )
