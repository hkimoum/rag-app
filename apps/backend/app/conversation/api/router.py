from core.config import settings
from fastapi import APIRouter

from app.conversation.api.v1.conversation import router as conversation_router

v1 = APIRouter(prefix=settings.FASTAPI_API_V1_PATH)

v1.include_router(conversation_router)
