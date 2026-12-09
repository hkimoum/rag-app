import uuid
from datetime import datetime

from sqlmodel import Field

from apps.backend.app.conversation.schema.conversation_base import ConversationBase
from apps.backend.utils.utc_datetime import get_datetime_utc


class Conversation(ConversationBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=get_datetime_utc)
    updated_at: datetime = Field(default_factory=get_datetime_utc)
