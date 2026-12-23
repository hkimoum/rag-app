from typing import Any

from sqlmodel import SQLModel

from app.message.schema.message_metadata import MessageMetadata


class AssistantMessageCreate(SQLModel):
    """What an assistant reply carries when it is saved: its text, UI parts and usage."""

    content: str
    parts: list[dict[str, Any]] | None = None
    metadata_: MessageMetadata | None = None
