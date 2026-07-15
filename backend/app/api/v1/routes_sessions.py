from fastapi import APIRouter, Depends, Query, status

from ...api.dependencies import get_session_repository
from ...core.exceptions import AppError
from ...repositories.session_repository import SessionRepository
from ...schemas.sessions import (
    DiagnosisSessionCreate,
    DiagnosisSessionListResponse,
    DiagnosisSessionResponse,
    DiagnosisSessionUpdate,
)

router = APIRouter(prefix="/sessions")


@router.post("", response_model=DiagnosisSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    payload: DiagnosisSessionCreate,
    repository: SessionRepository = Depends(get_session_repository),
) -> DiagnosisSessionResponse:
    return repository.create(payload)


@router.get("", response_model=DiagnosisSessionListResponse)
async def list_sessions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    repository: SessionRepository = Depends(get_session_repository),
) -> DiagnosisSessionListResponse:
    items, total = repository.list(limit=limit, offset=offset)
    return DiagnosisSessionListResponse(items=items, total=total)


@router.get("/{session_id}", response_model=DiagnosisSessionResponse)
async def get_session(
    session_id: str,
    repository: SessionRepository = Depends(get_session_repository),
) -> DiagnosisSessionResponse:
    session = repository.get(session_id)
    if session is None:
        raise AppError(
            code="SESSION_NOT_FOUND",
            message="The requested diagnosis session was not found.",
            status_code=404,
        )
    return session


@router.patch("/{session_id}", response_model=DiagnosisSessionResponse)
async def update_session(
    session_id: str,
    payload: DiagnosisSessionUpdate,
    repository: SessionRepository = Depends(get_session_repository),
) -> DiagnosisSessionResponse:
    session = repository.update(session_id, payload)
    if session is None:
        raise AppError(
            code="SESSION_NOT_FOUND",
            message="The requested diagnosis session was not found.",
            status_code=404,
        )
    return session
