import uuid
from datetime import datetime

from app.conversation.schema.conversation_base import ConversationBase


class ConversationRead(ConversationBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
