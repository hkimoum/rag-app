import uuid
from datetime import datetime

from sqlmodel import Field

from app.attachment.schema.attachment_base import AttachmentBase
from utils.utc_datetime import get_datetime_utc


class Attachment(AttachmentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    storage_key: str = Field(max_length=1024, unique=True)
    created_at: datetime = Field(default_factory=get_datetime_utc)
    updated_at: datetime = Field(default_factory=get_datetime_utc)
