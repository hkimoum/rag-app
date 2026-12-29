from fastapi import APIRouter

from app.attachment.api.v1.attachment import router as attachment_router
from core.config import settings

v1 = APIRouter(prefix=settings.FASTAPI_API_V1_PATH)

v1.include_router(attachment_router)
