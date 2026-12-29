import uuid
from datetime import datetime

from app.attachment.schema.attachment_base import AttachmentBase


class AttachmentRead(AttachmentBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
