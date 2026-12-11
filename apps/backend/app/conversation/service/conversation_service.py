import uuid

from common.exception.not_found import NotFoundException
from common.schema.message import Message
from common.schema.paginated_response import PaginatedResponse

from app.conversation.model.conversation import Conversation
from app.conversation.repo.conversation_repo import ConversationRepository
from app.conversation.schema.conversation_create import ConversationCreate
from app.conversation.schema.conversation_read import ConversationRead
from app.conversation.schema.conversation_update import ConversationUpdate
from app.conversation.service.conversation_service_base import (
    ConversationServiceBase,
)


class ConversationService(ConversationServiceBase):
    def __init__(self, repository: ConversationRepository):
        self.repository = repository

    def get_conversations(self, page: int, size: int) -> PaginatedResponse[ConversationRead]:
        total = self.repository.count_conversations()
        conversations = self.repository.get_conversations(offset=(page - 1) * size, limit=size)
        return PaginatedResponse[ConversationRead](
            items=[ConversationRead.model_validate(conversation) for conversation in conversations],
            total=total,
            page=page,
            size=size,
        )

    def get_conversation(self, conversation_id: uuid.UUID) -> ConversationRead:
        return ConversationRead.model_validate(self._get_existing(conversation_id))

    def create_conversation(self, conversation_in: ConversationCreate) -> ConversationRead:
        conversation = self.repository.create_conversation(conversation_in)
        return ConversationRead.model_validate(conversation)

    def update_conversation(
        self, conversation_id: uuid.UUID, conversation_in: ConversationUpdate
    ) -> ConversationRead:
        conversation = self.repository.update_conversation(
            self._get_existing(conversation_id), conversation_in
        )
        return ConversationRead.model_validate(conversation)

    def delete_conversation(self, conversation_id: uuid.UUID) -> Message:
        self.repository.delete_conversation(self._get_existing(conversation_id))
        return Message(message="Conversation deleted successfully")

    def _get_existing(self, conversation_id: uuid.UUID) -> Conversation:
        conversation = self.repository.get_conversation(conversation_id)
        if not conversation:
            raise NotFoundException(f"Conversation {conversation_id} not found")
        return conversation
