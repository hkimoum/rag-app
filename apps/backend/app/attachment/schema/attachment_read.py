import uuid
from datetime import datetime

from app.attachment.schema.attachment_base import AttachmentBase
from app.attachment.schema.attachment_status import AttachmentStatus


class AttachmentRead(AttachmentBase):
    id: uuid.UUID
    status: AttachmentStatus
    created_at: datetime
    updated_at: datetime
