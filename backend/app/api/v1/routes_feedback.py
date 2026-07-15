from fastapi import APIRouter, Depends

from ...api.dependencies import get_feedback_repository, get_session_repository
from ...core.exceptions import AppError
from ...repositories.feedback_repository import FeedbackRepository
from ...repositories.session_repository import SessionRepository
from ...schemas.feedback import FeedbackCreate, FeedbackResponse

router = APIRouter(prefix="/sessions/{session_id}/feedback")


@router.post("", response_model=FeedbackResponse, status_code=201)
async def create_feedback(
    session_id: str,
    payload: FeedbackCreate,
    session_repository: SessionRepository = Depends(get_session_repository),
    feedback_repository: FeedbackRepository = Depends(get_feedback_repository),
) -> FeedbackResponse:
    if session_repository.get(session_id) is None:
        raise AppError(
            code="SESSION_NOT_FOUND",
            message="The requested diagnosis session was not found.",
            status_code=404,
        )

    return feedback_repository.create(session_id, payload)


@router.get("", response_model=list[FeedbackResponse])
async def list_feedback(
    session_id: str,
    session_repository: SessionRepository = Depends(get_session_repository),
    feedback_repository: FeedbackRepository = Depends(get_feedback_repository),
) -> list[FeedbackResponse]:
    if session_repository.get(session_id) is None:
        raise AppError(
            code="SESSION_NOT_FOUND",
            message="The requested diagnosis session was not found.",
            status_code=404,
        )

    return feedback_repository.list_for_session(session_id)
