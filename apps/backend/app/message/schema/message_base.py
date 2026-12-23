from typing import Any

from sqlmodel import Field, SQLModel

from app.message.schema.feedback import Feedback
from app.message.schema.message_metadata import MessageMetadata


class MessageBase(SQLModel):
    role: str
    content: str
    # AI SDK `UIMessage.parts`, stored as `useChat` built them.
    parts: list[dict[str, Any]] = Field(default_factory=list)
    metadata_: MessageMetadata | None = Field(
        default=None,
        serialization_alias="metadata",
    )
    feedback: Feedback = Feedback.NEUTRAL
