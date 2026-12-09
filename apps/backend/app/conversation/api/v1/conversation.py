from fastapi import APIRouter

from apps.backend.app.conversation.schema.conversation_create import ConversationCreate
from apps.backend.app.conversation.schema.conversation_read import ConversationRead
from apps.backend.app.conversation.service.conversation_service_base import (
    ConversationServiceDep,
)

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("/", response_model=list[ConversationRead])
def get_conversations(service: ConversationServiceDep):
    return service.get_conversations()


@router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(conversation_id: str, service: ConversationServiceDep):
    return service.get_conversation(conversation_id)


@router.post("/", response_model=ConversationRead)
def create_conversation(
    conversation: ConversationCreate, service: ConversationServiceDep
):
    return service.create_conversation(conversation)


@router.put("/{conversation_id}", response_model=ConversationRead)
def update_conversation(
    conversation_id: str,
    updated_conversation: ConversationCreate,
    service: ConversationServiceDep,
):
    return service.update_conversation(conversation_id, updated_conversation)


@router.delete("/{conversation_id}", response_model=bool)
def delete_conversation(conversation_id: str, service: ConversationServiceDep):
    return service.delete_conversation(conversation_id)
