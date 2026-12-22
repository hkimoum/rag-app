from sqlmodel import Session

from app.message.repo.message_repo import MessageRepository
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
