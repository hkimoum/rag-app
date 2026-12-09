from fastapi import APIRouter

from apps.backend.app.conversation.api.v1 import router as conversation_router
from apps.backend.core.config import settings

v1 = APIRouter(prefix=settings.FASTAPI_API_V1_PATH)

v1.include_router(conversation_router)