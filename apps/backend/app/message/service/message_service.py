import uuid

from app.message.repo.message_repo import MessageRepository
from app.message.schema.message_create import MessageCreate
from app.message.schema.message_metadata import MessageMetadata
from app.message.schema.message_read import MessageRead
from app.message.service.message_service_base import MessageServiceBase


class MessageService(MessageServiceBase):
    def __init__(self, repository: MessageRepository):
        self.repository = repository

    def get_messages(self, conversation_id: uuid.UUID) -> list[MessageRead]:
        messages = self.repository.get_messages(conversation_id)
        return [MessageRead.model_validate(message) for message in messages]

    def create_user_message(
        self, conversation_id: uuid.UUID, content: str
    ) -> MessageRead:
        message = self.repository.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="user",
                content=content,
            )
        )
        return MessageRead.model_validate(message)

    def create_assistant_message(
        self,
        conversation_id: uuid.UUID,
        content: str,
        metadata: MessageMetadata | None = None,
    ) -> MessageRead:
        message = self.repository.create_message(
            MessageCreate(
                conversation_id=conversation_id,
                role="assistant",
                content=content,
                metadata_=metadata,
            )
        )
        return MessageRead.model_validate(message)
