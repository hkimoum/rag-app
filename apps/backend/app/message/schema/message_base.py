from sqlmodel import Field, SQLModel

from app.message.schema.message_metadata import MessageMetadata


class MessageBase(SQLModel):
    role: str
    content: str
    metadata_: MessageMetadata | None = Field(
        default=None,
        serialization_alias="metadata",
    )
