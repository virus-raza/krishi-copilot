from fastapi import APIRouter

from .routes_capabilities import router as capabilities_router
from .routes_conversation import router as conversation_router
from .routes_diagnosis import router as diagnosis_router
from .routes_feedback import router as feedback_router
from .routes_health import router as health_router
from .routes_knowledge import router as knowledge_router
from .routes_multimodal import router as multimodal_router
from .routes_sessions import router as sessions_router
from .routes_uploads import router as uploads_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(capabilities_router, tags=["capabilities"])
api_router.include_router(sessions_router, tags=["sessions"])
api_router.include_router(conversation_router, tags=["conversation"])
api_router.include_router(feedback_router, tags=["feedback"])
api_router.include_router(knowledge_router, tags=["knowledge"])
api_router.include_router(multimodal_router, tags=["multimodal"])
api_router.include_router(diagnosis_router, tags=["diagnosis"])
api_router.include_router(uploads_router, tags=["uploads"])
