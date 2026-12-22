"""Database column type that keeps `MessageMetadata` as JSON."""

from typing import Any

from sqlalchemy import JSON
from sqlalchemy.types import TypeDecorator

from app.message.schema.message_metadata import MessageMetadata


class MessageMetadataType(TypeDecorator[MessageMetadata]):
    """Writes `MessageMetadata` to a JSON column and loads it back as the model."""

    impl = JSON
    cache_ok = True

    def process_bind_param(
        self, value: MessageMetadata | None, dialect: Any
    ) -> dict[str, Any] | None:
        return None if value is None else value.model_dump(mode="json")

    def process_result_value(
        self, value: dict[str, Any] | None, dialect: Any
    ) -> MessageMetadata | None:
        return None if value is None else MessageMetadata.model_validate(value)
