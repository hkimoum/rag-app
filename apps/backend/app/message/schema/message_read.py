import uuid
from datetime import datetime

from app.message.schema.message_base import MessageBase


class MessageRead(MessageBase):
    id: uuid.UUID
    created_at: datetime
