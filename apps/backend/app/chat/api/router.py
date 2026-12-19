from fastapi import APIRouter

from app.chat.api.v1.chat import router as chat_router
from core.config import settings

v1 = APIRouter(prefix=settings.FASTAPI_API_V1_PATH)

v1.include_router(chat_router)
