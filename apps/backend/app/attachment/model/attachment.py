import uuid
from datetime import datetime

from sqlmodel import Field, String

from app.attachment.schema.attachment_base import AttachmentBase
from app.attachment.schema.attachment_status import AttachmentStatus
from utils.utc_datetime import get_datetime_utc


class Attachment(AttachmentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    storage_key: str = Field(max_length=1024, unique=True)
    status: AttachmentStatus = Field(
        default=AttachmentStatus.EMBEDDING, sa_type=String(20)
    )
    created_at: datetime = Field(default_factory=get_datetime_utc)
    updated_at: datetime = Field(default_factory=get_datetime_utc)
