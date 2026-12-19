from fastapi import APIRouter

from app.message.api.v1.message import router as message_router
from core.config import settings

v1 = APIRouter(prefix=settings.FASTAPI_API_V1_PATH)

v1.include_router(message_router)
