from typing import Annotated
from uuid import UUID

from common.schema.message import Message
from common.schema.paginated_response import PaginatedResponse
from fastapi import APIRouter, Query

from app.conversation.schema.conversation_create import ConversationCreate
from app.conversation.schema.conversation_read import ConversationRead
from app.conversation.schema.conversation_update import ConversationUpdate
from app.conversation.service.conversation_service_dep import (
    ConversationServiceDep,
)

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("/", response_model=PaginatedResponse[ConversationRead])
def get_conversations(
    service: ConversationServiceDep,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 50,
):
    return service.get_conversations(page=page, size=size)


@router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(conversation_id: UUID, service: ConversationServiceDep):
    return service.get_conversation(conversation_id)


@router.post("/", response_model=ConversationRead)
def create_conversation(
    conversation_in: ConversationCreate, service: ConversationServiceDep
):
    return service.create_conversation(conversation_in)


@router.put("/{conversation_id}", response_model=ConversationRead)
def update_conversation(
    conversation_id: UUID,
    conversation_in: ConversationUpdate,
    service: ConversationServiceDep,
):
    return service.update_conversation(conversation_id, conversation_in)


@router.delete("/{conversation_id}", response_model=Message)
def delete_conversation(conversation_id: UUID, service: ConversationServiceDep):
    return service.delete_conversation(conversation_id)
