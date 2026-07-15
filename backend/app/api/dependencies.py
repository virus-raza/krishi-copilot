from fastapi import Depends

from ..config.settings import Settings, get_settings
from ..repositories.conversation_repository import ConversationRepository
from ..repositories.feedback_repository import FeedbackRepository
from ..repositories.session_repository import SessionRepository


def get_session_repository(settings: Settings = Depends(get_settings)) -> SessionRepository:
    return SessionRepository(settings.database_url)


def get_conversation_repository(
    settings: Settings = Depends(get_settings),
) -> ConversationRepository:
    return ConversationRepository(settings.database_url)


def get_feedback_repository(settings: Settings = Depends(get_settings)) -> FeedbackRepository:
    return FeedbackRepository(settings.database_url)
