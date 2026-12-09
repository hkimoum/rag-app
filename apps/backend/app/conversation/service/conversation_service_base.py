from abc import ABC, abstractmethod

from app.conversation.schema.conversation_create import ConversationCreate
from app.conversation.schema.conversation_read import ConversationRead


class ConversationServiceBase(ABC):
    @abstractmethod
    def get_conversations(self) -> list[ConversationRead]:
        pass

    @abstractmethod
    def get_conversation(self, conversation_id: str) -> ConversationRead:
        pass

    @abstractmethod
    def create_conversation(self, conversation: ConversationCreate) -> ConversationRead:
        pass

    @abstractmethod
    def update_conversation(
        self, conversation_id: str, updated_conversation: ConversationCreate
    ) -> ConversationRead:
        pass

    @abstractmethod
    def delete_conversation(self, conversation_id: str) -> bool:
        pass
