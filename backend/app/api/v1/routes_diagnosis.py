import httpx
from fastapi import APIRouter, Depends

from ...config.settings import Settings, get_settings
from ...core.exceptions import AppError
from ...llm.genai_client import GenAIClient
from ...llm.genai_provider import GenAILLMProvider
from ...schemas.diagnosis import DiagnosisAnalyzeRequest, DiagnosisAnalyzeResponse
from ...services.ai_orchestrator import AIOrchestrator
from ...services.orchestrator_contracts import OrchestratorInput

router = APIRouter(prefix="/diagnosis")


def get_ai_orchestrator(settings: Settings = Depends(get_settings)) -> AIOrchestrator:
    llm_provider = None
    if not settings.enable_mock_ai and settings.genai_api_key:
        llm_provider = GenAILLMProvider(
            GenAIClient(
                settings.genai_api_endpoint,
                settings.genai_api_key,
                settings.genai_timeout_seconds,
                settings.genai_verify_ssl,
            ),
            settings.genai_chat_model,
        )
    return AIOrchestrator(
        rag_index_path=settings.resolved_rag_index_path,
        prompt_dir=settings.resolved_prompt_dir,
        llm_provider=llm_provider,
    )


@router.post("/analyze", response_model=DiagnosisAnalyzeResponse)
async def analyze_diagnosis(
    payload: DiagnosisAnalyzeRequest,
    orchestrator: AIOrchestrator = Depends(get_ai_orchestrator),
) -> DiagnosisAnalyzeResponse:
    try:
        return await orchestrator.analyze(
            OrchestratorInput(
                session_id=payload.session_id,
                language=payload.language,
                text=payload.text,
                image_path=payload.image_uri,
                audio_path=payload.audio_uri,
                metadata={
                    "crop": payload.crop or "",
                    "location_name": payload.location_name or "",
                    "soil_info": payload.soil_info or "",
                    "weather_summary": payload.weather_summary or "",
                },
            )
        )
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in {401, 403}:
            raise AppError(
                code="LLM_PROVIDER_AUTH_ERROR",
                message="The LLM provider rejected the configured API key. Check GENAI_API_KEY in .env.",
                status_code=502,
                details={"provider_status_code": exc.response.status_code},
            ) from exc
        raise AppError(
            code="LLM_PROVIDER_ERROR",
            message="The configured LLM provider returned an error.",
            status_code=502,
            details={"provider_status_code": exc.response.status_code},
        ) from exc
    except httpx.HTTPError as exc:
        raise AppError(
            code="LLM_PROVIDER_ERROR",
            message="The configured LLM provider could not complete the request.",
            status_code=502,
        ) from exc
    except ValueError as exc:
        raise AppError(
            code="ORCHESTRATION_INPUT_REJECTED",
            message=str(exc),
            status_code=400,
        ) from exc
