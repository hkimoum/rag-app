from fastapi import APIRouter, FastAPI

from app.conversation.api.router import v1 as conversation_v1_router

router = APIRouter()
router.include_router(conversation_v1_router)


def register_routers(app: FastAPI) -> None:
    app.include_router(router)
