import uuid
from typing import Any

from app.message.repo.message_repo import MessageRepository
from app.message.schema.assistant_message_create import AssistantMessageCreate
from app.message.schema.feedback import Feedback
from app.message.schema.message_create import MessageCreate
from app.message.schema.message_read import MessageRead
from app.message.service.message_service_base import MessageServiceBase
from common.exception.not_found import NotFoundException


class MessageService(MessageServiceBase):
    def __init__(self, repository: MessageRepository):
        self.repository = repository

    def get_messages(self, conversation_id: uuid.UUID) -> list[MessageRead]:
        messages = self.repository.get_messages(conversation_id)
        return [MessageRead.model_validate(message) for message in messages]

    def create_user_message(
        self,
        conversation_id: uuid.UUID,
        content: str,
        parts: list[dict[str, Any]] | None = None,
    ) -> MessageRead:
        message = self.repository.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="user",
                content=content,
                parts=self._parts_or_single_text_part(parts, content),
            )
        )
        return MessageRead.model_validate(message)

    def create_assistant_message(
        self,
        conversation_id: uuid.UUID,
        message_in: AssistantMessageCreate,
        message_id: uuid.UUID | None = None,
    ) -> MessageRead:
        message = self.repository.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="assistant",
                content=message_in.content,
                parts=self._parts_or_single_text_part(
                    message_in.parts, message_in.content
                ),
                metadata_=message_in.metadata_,
            ),
            message_id=message_id,
        )
        return MessageRead.model_validate(message)

    def update_feedback(
        self, conversation_id: uuid.UUID, message_id: uuid.UUID, feedback: Feedback
    ) -> MessageRead:
        message = self.repository.get_message(conversation_id, message_id)
        if message is None:
            raise NotFoundException(f"Message {message_id} not found")
        updated = self.repository.update_feedback(message, feedback)
        return MessageRead.model_validate(updated)

    @staticmethod
    def _parts_or_single_text_part(
        parts: list[dict[str, Any]] | None, content: str
    ) -> list[dict[str, Any]]:
        """Callers without UI parts still get a message the frontend can render."""
        if parts:
            return parts
        return [{"type": "text", "text": content}]
