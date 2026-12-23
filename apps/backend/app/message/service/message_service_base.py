import uuid
from abc import ABC, abstractmethod
from typing import Any

from app.message.schema.assistant_message_create import AssistantMessageCreate
from app.message.schema.feedback import Feedback
from app.message.schema.message_read import MessageRead


class MessageServiceBase(ABC):
    @abstractmethod
    def get_messages(self, conversation_id: uuid.UUID) -> list[MessageRead]:
        pass

    @abstractmethod
    def create_user_message(
        self,
        conversation_id: uuid.UUID,
        content: str,
        parts: list[dict[str, Any]] | None = None,
    ) -> MessageRead:
        pass

    @abstractmethod
    def create_assistant_message(
        self,
        conversation_id: uuid.UUID,
        message_in: AssistantMessageCreate,
        message_id: uuid.UUID | None = None,
    ) -> MessageRead:
        pass

    @abstractmethod
    def update_feedback(
        self, conversation_id: uuid.UUID, message_id: uuid.UUID, feedback: Feedback
    ) -> MessageRead:
        pass
