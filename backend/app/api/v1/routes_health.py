from fastapi import APIRouter

from ...schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok", service="krishi-copilot-backend", version="0.1.0")
