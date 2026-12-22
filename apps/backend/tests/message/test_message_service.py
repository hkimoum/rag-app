from sqlmodel import Session

from app.message.repo.message_repo import MessageRepository
from app.message.schema.message_metadata import MessageMetadata, TokenUsage
from app.message.service.message_service import MessageService
from core.database import engine


def test_service_creates_user_and_assistant_messages_and_reads_them(insert_conversation):
    conversation = insert_conversation(title="Message service")

    with Session(engine) as session:
        service = MessageService(MessageRepository(session))
        user_message = service.create_user_message(conversation.id, "Question")
        assistant_message = service.create_assistant_message(
            conversation.id, "Answer"
        )
        messages = service.get_messages(conversation.id)

    assert user_message.role == "user"
    assert user_message.content == "Question"
    assert assistant_message.role == "assistant"
    assert assistant_message.content == "Answer"
    assert {message.id for message in messages} == {
        user_message.id,
        assistant_message.id,
    }


def test_assistant_message_persists_metadata(insert_conversation):
    conversation = insert_conversation(title="Usage")
    metadata = MessageMetadata(
        model="test-model",
        usage=TokenUsage(input_tokens=30, output_tokens=12, total_tokens=42),
    )

    with Session(engine) as session:
        service = MessageService(MessageRepository(session))
        service.create_assistant_message(conversation.id, "Answer", metadata)
        stored = service.get_messages(conversation.id)[0]

    assert stored.metadata_ == metadata
