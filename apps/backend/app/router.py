from typing import Any

from fastapi import APIRouter, FastAPI

from app.attachment.api.router import v1 as attachment_v1_router
from app.chat.api.router import v1 as chat_v1_router
from app.conversation.api.router import v1 as conversation_v1_router
from app.message.api.router import v1 as message_v1_router
from common.schema.api_response import ApiResponse

ENVELOPED_VALIDATION_ERROR_RESPONSE = {
    422: {
        "model": ApiResponse[list[dict[str, Any]]],
        "description": "Validation Error",
    }
}

router = APIRouter(responses=ENVELOPED_VALIDATION_ERROR_RESPONSE)
router.include_router(attachment_v1_router)
router.include_router(conversation_v1_router)
router.include_router(message_v1_router)
router.include_router(chat_v1_router)


def register_routers(app: FastAPI) -> None:
    app.include_router(router)
