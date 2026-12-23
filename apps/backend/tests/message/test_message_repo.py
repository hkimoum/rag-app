from sqlalchemy import text
from sqlmodel import Session

from app.message.repo.message_repo import MessageRepository
from app.message.schema.message_create import MessageCreate
from core.database import engine


def test_create_and_get_messages_are_scoped_to_conversation(insert_conversation):
    conversation = insert_conversation(title="Message owner")
    other_conversation = insert_conversation(title="Other conversation")

    with Session(engine) as session:
        repository = MessageRepository(session)
        created = repository.create_message(
            MessageCreate(conversation_id=conversation.id, role="user", content="Hello")
        )
        repository.create_message(
            MessageCreate(
                conversation_id=other_conversation.id,
                role="assistant",
                content="Unrelated",
            )
        )

        messages = repository.get_messages(conversation.id)

    assert len(messages) == 1
    assert messages[0].id == created.id
    assert messages[0].conversation_id == conversation.id
    assert messages[0].role == "user"
    assert messages[0].content == "Hello"
    assert messages[0].created_at is not None
    assert messages[0].updated_at is not None


def test_feedback_is_stored_as_lowercase_value(insert_conversation):
    conversation = insert_conversation(title="Feedback storage")
    with Session(engine) as session:
        message = MessageRepository(session).create_message(
            MessageCreate(
                conversation_id=conversation.id, role="assistant", content="Hi"
            )
        )
        raw = session.execute(
            text("SELECT feedback FROM message WHERE id = :id"), {"id": message.id}
        ).scalar_one()
    assert raw == "neutral"
