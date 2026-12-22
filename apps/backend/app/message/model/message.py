import uuid
from datetime import datetime

from sqlmodel import Field

from app.message.schema.message_base import MessageBase
from utils.utc_datetime import get_datetime_utc


class Message(MessageBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")
    created_at: datetime = Field(default_factory=get_datetime_utc)
    updated_at: datetime = Field(default_factory=get_datetime_utc)
