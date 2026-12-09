from apps.backend.app.conversation.repo.conversation_repo import ConversationRepository
from apps.backend.app.conversation.schema.conversation_create import ConversationCreate
from apps.backend.app.conversation.schema.conversation_read import ConversationRead
from apps.backend.app.conversation.service.conversation_service_base import (
    ConversationServiceBase,
)
from apps.backend.common.exception.not_found import NotFoundException


class ConversationService(ConversationServiceBase):
    def __init__(self, repository: ConversationRepository):
        self.repository = repository

    def get_conversations(self) -> list[ConversationRead]:
        conversations = self.repository.get_conversations()
        return [
            ConversationRead.model_validate(conversation)
            for conversation in conversations
        ]

    def get_conversation(self, conversation_id: str) -> ConversationRead:
        conversation = self.repository.get_conversation(conversation_id)
        if not conversation:
            raise NotFoundException(f"Conversation {conversation_id} not found")
        return ConversationRead.model_validate(conversation)

    def create_conversation(self, conversation: ConversationCreate) -> ConversationRead:
        created_conversation = self.repository.create_conversation(conversation)
        return ConversationRead.model_validate(created_conversation)

    def update_conversation(
        self, conversation_id: str, updated_conversation: ConversationCreate
    ) -> ConversationRead:
        conversation = self.repository.update_conversation(
            conversation_id, updated_conversation
        )
        if not conversation:
            raise NotFoundException(f"Conversation {conversation_id} not found")
        return ConversationRead.model_validate(conversation)

    def delete_conversation(self, conversation_id: str) -> bool:
        deleted = self.repository.delete_conversation(conversation_id)
        if not deleted:
            raise NotFoundException(f"Conversation {conversation_id} not found")
        return deleted
