from sqlmodel import Session

from app.message.repo.message_repo import MessageRepository
from app.message.schema.message_create import MessageCreate
from app.message.schema.message_metadata import MessageMetadata, TokenUsage
from core.database import engine

URL = "/api/v1/conversations/{}/messages/"


def test_get_messages_returns_messages_for_conversation(client, insert_conversation):
    conversation = insert_conversation(title="Message API")
    other_conversation = insert_conversation(title="Other conversation")

    with Session(engine) as session:
        repository = MessageRepository(session)
        repository.create_message(
            MessageCreate(conversation_id=conversation.id, role="user", content="Hello")
        )
        repository.create_message(
            MessageCreate(
                conversation_id=other_conversation.id,
                role="assistant",
                content="Not included",
            )
        )
        repository.create_message(
            MessageCreate(
                conversation_id=conversation.id,
                role="assistant",
                content="Hi",
                metadata_=MessageMetadata(
                    model="m",
                    usage=TokenUsage(input_tokens=1, output_tokens=2, total_tokens=3),
                ),
            )
        )

    response = client.get(URL.format(conversation.id))

    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "2 messages were fetched successfully"
    assert len(body["data"]) == 2
    assert body["data"][0]["role"] == "user"
    assert body["data"][0]["content"] == "Hello"
    assert body["data"][0]["metadata"] is None
    assert body["data"][0]["feedback"] == "neutral"
    assert body["data"][1]["metadata"] == {
        "model": "m",
        "usage": {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3},
    }
    assert "conversation_id" not in body["data"][0]
    assert "updated_at" not in body["data"][0]


def test_get_messages_returns_empty_list_for_conversation_without_messages(
    client, insert_conversation
):
    conversation = insert_conversation(title="Empty conversation")

    response = client.get(URL.format(conversation.id))

    assert response.status_code == 200
    assert response.json() == {
        "message": "0 messages were fetched successfully",
        "data": [],
    }
