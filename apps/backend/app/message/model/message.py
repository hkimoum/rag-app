import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Column, Field

from app.message.model.message_metadata_type import MessageMetadataType
from app.message.schema.message_base import MessageBase
from app.message.schema.message_metadata import MessageMetadata
from utils.utc_datetime import get_datetime_utc


class Message(MessageBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")
    parts: list[dict[str, Any]] = Field(
        default_factory=list,
        sa_column=Column(JSONB, nullable=False, server_default=text("'[]'::jsonb")),
    )
    metadata_: MessageMetadata | None = Field(
        default=None,
        sa_column=Column("metadata", MessageMetadataType),
        serialization_alias="metadata",
    )
    created_at: datetime = Field(default_factory=get_datetime_utc)
    updated_at: datetime = Field(default_factory=get_datetime_utc)
