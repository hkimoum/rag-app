from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.conversation.schema.conversation_create import ConversationCreate
from app.conversation.schema.conversation_read import ConversationRead
from app.conversation.schema.conversation_update import ConversationUpdate
from app.conversation.service.conversation_service_dep import (
    ConversationServiceDep,
)
from common.schema.api_response import ApiResponse
from common.schema.paginated_response import PaginatedResponse

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("/")
def get_conversations(
    service: ConversationServiceDep,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> ApiResponse[PaginatedResponse[ConversationRead]]:
    conversations = service.get_conversations(page=page, size=size)
    fetched = len(conversations.items)
    noun = "conversation was" if fetched == 1 else "conversations were"
    return ApiResponse(
        message=f"{fetched} {noun} fetched successfully", data=conversations
    )


@router.get("/{conversation_id}")
def get_conversation(
    conversation_id: UUID, service: ConversationServiceDep
) -> ApiResponse[ConversationRead]:
    conversation = service.get_conversation(conversation_id)
    return ApiResponse(message="Conversation fetched successfully", data=conversation)


@router.post("/")
def create_conversation(
    conversation_in: ConversationCreate, service: ConversationServiceDep
) -> ApiResponse[ConversationRead]:
    conversation = service.create_conversation(conversation_in)
    return ApiResponse(message="Conversation created successfully", data=conversation)


@router.put("/{conversation_id}")
def update_conversation(
    conversation_id: UUID,
    conversation_in: ConversationUpdate,
    service: ConversationServiceDep,
) -> ApiResponse[ConversationRead]:
    conversation = service.update_conversation(conversation_id, conversation_in)
    return ApiResponse(message="Conversation updated successfully", data=conversation)


@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: UUID, service: ConversationServiceDep
) -> ApiResponse[None]:
    service.delete_conversation(conversation_id)
    return ApiResponse(message="Conversation deleted successfully", data=None)
