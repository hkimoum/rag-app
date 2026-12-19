import uuid

from app.message.schema.message_base import MessageBase


class MessageCreate(MessageBase):
    conversation_id: uuid.UUID
