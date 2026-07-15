from pathlib import Path
import re

import httpx
from fastapi import APIRouter, Depends

from ...config.settings import Settings, get_settings
from ...core.exceptions import AppError
from ...llm.genai_client import GenAIClient
from ...schemas.multimodal import (
    SpeechTranscriptionCreate,
    SpeechTranscriptionResponse,
    VisionAnalysisCreate,
    VisionAnalysisResponse,
    WeatherContextRequest,
    WeatherContextResponse,
)
from ...speech.provider import SpeechTranscriptionRequest
from ...speech.genai_provider import GenAISpeechProvider
from ...speech.stub_provider import StubSpeechProvider
from ...vision.provider import VisionAnalysisRequest
from ...vision.genai_provider import GenAIVisionProvider
from ...vision.stub_provider import StubVisionProvider
from ...weather.open_meteo_provider import OpenMeteoWeatherProvider
from ...weather.provider import WeatherRequest
from ...weather.stub_provider import StubWeatherProvider

router = APIRouter()


def _media_path(uri: str, settings: Settings) -> str:
    if uri.startswith("upload://"):
        filename = uri.removeprefix("upload://")
        upload_root = Path(settings.resolved_upload_dir).resolve()
        resolved = (upload_root / filename).resolve()
        if upload_root not in resolved.parents and resolved != upload_root:
            raise AppError(
                code="INVALID_MEDIA_REFERENCE",
                message="The uploaded media reference is invalid.",
                status_code=400,
            )
        return str(resolved)

    if uri.startswith("file://"):
        return uri.removeprefix("file://")

    return uri


def _raise_media_not_found(path: str) -> None:
    if not Path(path).exists():
        raise AppError(
            code="MEDIA_NOT_FOUND",
            message="The referenced media file could not be found.",
            status_code=404,
        )


def _provider_error_message(response: httpx.Response) -> str:
    text = response.text[:500].replace("\n", " ")
    text = re.sub(r"sk-[A-Za-z0-9]+", "sk-***", text)
    return text or f"Provider returned HTTP {response.status_code}."


@router.post("/vision/analyze", response_model=VisionAnalysisResponse)
async def analyze_image(
    payload: VisionAnalysisCreate,
    settings: Settings = Depends(get_settings),
) -> VisionAnalysisResponse:
    if payload.image.content_type not in settings.allowed_image_types:
        raise AppError(
            code="UNSUPPORTED_IMAGE_TYPE",
            message="This image type is not supported.",
            status_code=415,
            details={"allowed_types": settings.allowed_image_types},
        )

    image_path = _media_path(payload.image.uri, settings)

    if not settings.enable_mock_ai and settings.genai_api_key:
        _raise_media_not_found(image_path)
        provider = GenAIVisionProvider(
            GenAIClient(
                settings.genai_api_endpoint,
                settings.genai_api_key,
                settings.genai_timeout_seconds,
                settings.genai_verify_ssl,
            ),
            settings.genai_vision_model,
        )
    else:
        provider = StubVisionProvider()
    try:
        result = await provider.analyze(
            VisionAnalysisRequest(
                image_path=image_path,
                language=payload.language,
                metadata={"crop_hint": payload.crop_hint or ""},
            )
        )
    except httpx.HTTPStatusError as exc:
        provider_message = _provider_error_message(exc.response)
        if exc.response.status_code in {401, 403}:
            raise AppError(
                code="VISION_PROVIDER_AUTH_ERROR",
                message="The vision provider rejected the configured API key. Check GENAI_API_KEY in .env.",
                status_code=502,
                details={"provider_status_code": exc.response.status_code, "provider_message": provider_message},
            ) from exc
        raise AppError(
            code="VISION_PROVIDER_ERROR",
            message=f"The vision provider returned an error: {provider_message}",
            status_code=502,
            details={"provider_status_code": exc.response.status_code, "provider_message": provider_message},
        ) from exc
    except httpx.HTTPError as exc:
        raise AppError(
            code="VISION_PROVIDER_ERROR",
            message="The vision provider could not complete the request.",
            status_code=502,
        ) from exc
    return VisionAnalysisResponse(
        status="live" if provider.provider_name.startswith("genai") else "stubbed",
        provider=provider.provider_name,
        result=result,
        message="Image analysis completed." if provider.provider_name.startswith("genai") else "Image analysis contract is ready. Real vision integration is not connected yet.",
    )


@router.post("/speech/transcribe", response_model=SpeechTranscriptionResponse)
async def transcribe_audio(
    payload: SpeechTranscriptionCreate,
    settings: Settings = Depends(get_settings),
) -> SpeechTranscriptionResponse:
    if payload.audio.content_type not in settings.allowed_audio_types:
        raise AppError(
            code="UNSUPPORTED_AUDIO_TYPE",
            message="This audio type is not supported.",
            status_code=415,
            details={"allowed_types": settings.allowed_audio_types},
        )

    audio_path = _media_path(payload.audio.uri, settings)

    if not settings.enable_mock_ai and settings.genai_api_key:
        _raise_media_not_found(audio_path)
        provider = GenAISpeechProvider(
            GenAIClient(
                settings.genai_api_endpoint,
                settings.genai_api_key,
                settings.genai_timeout_seconds,
                settings.genai_verify_ssl,
            ),
            settings.genai_speech_model,
        )
    else:
        provider = StubSpeechProvider()
    try:
        result = await provider.transcribe(
            SpeechTranscriptionRequest(
                audio_path=audio_path,
                expected_language=payload.expected_language,
            )
        )
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in {401, 403}:
            raise AppError(
                code="SPEECH_PROVIDER_AUTH_ERROR",
                message="The speech provider rejected the configured API key. Check GENAI_API_KEY in .env.",
                status_code=502,
                details={"provider_status_code": exc.response.status_code},
            ) from exc
        raise AppError(
            code="SPEECH_PROVIDER_ERROR",
            message="The speech provider returned an error.",
            status_code=502,
            details={"provider_status_code": exc.response.status_code},
        ) from exc
    except httpx.HTTPError as exc:
        raise AppError(
            code="SPEECH_PROVIDER_ERROR",
            message="The speech provider could not complete the request.",
            status_code=502,
        ) from exc
    return SpeechTranscriptionResponse(
        status="live" if provider.provider_name.startswith("genai") else "stubbed",
        provider=provider.provider_name,
        result=result,
        message="Speech transcription completed." if provider.provider_name.startswith("genai") else "Speech transcription contract is ready. Real Whisper integration is not connected yet.",
    )


def _weather_provider(settings: Settings):
    if settings.weather_provider.lower() in {"open_meteo", "open-meteo", "openmeteo"}:
        return OpenMeteoWeatherProvider(
            api_endpoint=settings.weather_api_endpoint,
            geocoding_endpoint=settings.weather_geocoding_endpoint,
            timeout_seconds=settings.weather_timeout_seconds,
            verify_ssl=settings.weather_verify_ssl,
        )
    return StubWeatherProvider()


@router.post("/weather/context", response_model=WeatherContextResponse)
async def get_weather_context(
    payload: WeatherContextRequest,
    settings: Settings = Depends(get_settings),
) -> WeatherContextResponse:
    provider = _weather_provider(settings)
    try:
        result = await provider.get_context(
            WeatherRequest(
                latitude=payload.latitude,
                longitude=payload.longitude,
                location_name=payload.location_name,
            )
        )
    except ValueError as exc:
        raise AppError(
            code="WEATHER_LOCATION_ERROR",
            message=str(exc),
            status_code=400,
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise AppError(
            code="WEATHER_PROVIDER_ERROR",
            message="The weather provider returned an error.",
            status_code=502,
            details={"provider_status_code": exc.response.status_code},
        ) from exc
    except httpx.HTTPError as exc:
        raise AppError(
            code="WEATHER_PROVIDER_ERROR",
            message="The weather provider could not complete the request.",
            status_code=502,
        ) from exc

    is_live = provider.provider_name == "open_meteo"
    return WeatherContextResponse(
        status="live" if is_live else "stubbed",
        provider=provider.provider_name,
        result=result,
        message="Weather context completed." if is_live else "Weather context contract is ready. Real weather provider integration is not connected yet.",
    )
