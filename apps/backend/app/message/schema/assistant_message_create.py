from typing import Any

from sqlmodel import SQLModel

from app.message.schema.message_metadata import MessageMetadata


class AssistantMessageCreate(SQLModel):
    content: str
    parts: list[dict[str, Any]] | None = None
    metadata_: MessageMetadata | None = None
