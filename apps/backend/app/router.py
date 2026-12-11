from typing import Any

from fastapi import APIRouter, FastAPI

from app.conversation.api.router import v1 as conversation_v1_router
from common.schema.api_response import ApiResponse

# Document the enveloped 422 (common/exception/validation_error.py) instead of
# FastAPI's default {"detail": [...]} schema.
router = APIRouter(
    responses={
        422: {
            "model": ApiResponse[list[dict[str, Any]]],
            "description": "Validation Error",
        }
    }
)
router.include_router(conversation_v1_router)


def register_routers(app: FastAPI) -> None:
    app.include_router(router)
