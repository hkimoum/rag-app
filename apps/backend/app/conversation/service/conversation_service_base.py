import uuid
from abc import ABC, abstractmethod

from common.schema.message import Message
from common.schema.paginated_response import PaginatedResponse

from app.conversation.schema.conversation_create import ConversationCreate
from app.conversation.schema.conversation_read import ConversationRead
from app.conversation.schema.conversation_update import ConversationUpdate


class ConversationServiceBase(ABC):
    @abstractmethod
    def get_conversations(self, page: int, size: int) -> PaginatedResponse[ConversationRead]:
        pass

    @abstractmethod
    def get_conversation(self, conversation_id: uuid.UUID) -> ConversationRead:
        pass

    @abstractmethod
    def create_conversation(self, conversation_in: ConversationCreate) -> ConversationRead:
        pass

    @abstractmethod
    def update_conversation(
        self, conversation_id: uuid.UUID, conversation_in: ConversationUpdate
    ) -> ConversationRead:
        pass

    @abstractmethod
    def delete_conversation(self, conversation_id: uuid.UUID) -> Message:
        pass
