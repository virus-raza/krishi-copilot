from fastapi import APIRouter, Depends

from ...api.dependencies import get_conversation_repository, get_session_repository
from ...core.exceptions import AppError
from ...repositories.conversation_repository import ConversationRepository
from ...repositories.session_repository import SessionRepository
from ...schemas.conversation import (
    ConversationMessageCreate,
    ConversationMessageResponse,
    ConversationSummaryResponse,
)

router = APIRouter(prefix="/sessions/{session_id}/conversation")


@router.post("/messages", response_model=ConversationMessageResponse, status_code=201)
async def add_conversation_message(
    session_id: str,
    payload: ConversationMessageCreate,
    session_repository: SessionRepository = Depends(get_session_repository),
    conversation_repository: ConversationRepository = Depends(get_conversation_repository),
) -> ConversationMessageResponse:
    if session_repository.get(session_id) is None:
        raise AppError(
            code="SESSION_NOT_FOUND",
            message="The requested diagnosis session was not found.",
            status_code=404,
        )

    return conversation_repository.add_message(session_id, payload)


@router.get("", response_model=ConversationSummaryResponse)
async def get_conversation(
    session_id: str,
    session_repository: SessionRepository = Depends(get_session_repository),
    conversation_repository: ConversationRepository = Depends(get_conversation_repository),
) -> ConversationSummaryResponse:
    if session_repository.get(session_id) is None:
        raise AppError(
            code="SESSION_NOT_FOUND",
            message="The requested diagnosis session was not found.",
            status_code=404,
        )

    messages = conversation_repository.list_messages(session_id)
    return ConversationSummaryResponse(session_id=session_id, messages=messages, total=len(messages))
