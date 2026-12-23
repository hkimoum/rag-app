import uuid
from datetime import datetime

import pytest
from pydantic import ValidationError

from app.message.model.message import Message
from app.message.schema.message_create import MessageCreate
from app.message.schema.message_metadata import MessageMetadata
from app.message.schema.message_read import MessageRead


def test_model_has_conversation_foreign_key_and_timestamps():
    message = Message(conversation_id=uuid.uuid4(), role="user", content="Hello")

    foreign_key = next(iter(Message.__table__.c.conversation_id.foreign_keys))
    assert foreign_key.target_fullname == "conversation.id"
    assert message.id is not None
    assert message.created_at is not None
    assert message.updated_at is not None


def test_create_requires_conversation_id():
    with pytest.raises(ValidationError):
        MessageCreate(role="user", content="Hello")

    conversation_id = uuid.uuid4()
    message = MessageCreate(
        conversation_id=conversation_id, role="user", content="Hello"
    )
    assert message.model_dump() == {
        "conversation_id": conversation_id,
        "role": "user",
        "content": "Hello",
        "parts": [],
        "metadata_": None,
        "feedback": "neutral",
    }


def test_read_contains_requested_fields():
    message = MessageRead(
        id=uuid.uuid4(),
        role="assistant",
        content="Hi",
        created_at=datetime.now(),
    )

    assert set(message.model_dump()) == {
        "id",
        "role",
        "content",
        "parts",
        "metadata_",
        "feedback",
        "created_at",
    }


def test_metadata_from_usage_is_none_without_counts():
    assert MessageMetadata.from_usage("m", {}).usage is None
    metadata = MessageMetadata.from_usage(
        "m", {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3, "cache": 9}
    )
    assert metadata.usage.total_tokens == 3
