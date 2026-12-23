import uuid

import pytest
from sqlmodel import Session

from app.message.repo.message_repo import MessageRepository
from app.message.schema.message_create import MessageCreate
from app.message.schema.message_metadata import MessageMetadata, TokenUsage
from core.database import engine

URL = "/api/v1/conversations/{}/messages/"
FEEDBACK_URL = "/api/v1/conversations/{}/messages/{}"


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


def create_assistant_message(conversation_id: uuid.UUID, content: str = "Hi"):
    with Session(engine) as session:
        return MessageRepository(session).create_message(
            MessageCreate(
                conversation_id=conversation_id, role="assistant", content=content
            )
        )


def fetch_first_message_feedback(client, conversation_id: uuid.UUID) -> str:
    return client.get(URL.format(conversation_id)).json()["data"][0]["feedback"]


def test_patch_feedback_updates_message(client, insert_conversation):
    conversation = insert_conversation(title="Feedback")
    message = create_assistant_message(conversation.id)

    response = client.patch(
        FEEDBACK_URL.format(conversation.id, message.id), json={"feedback": "positive"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "Message feedback updated successfully"
    assert body["data"]["id"] == str(message.id)
    assert body["data"]["feedback"] == "positive"
    assert fetch_first_message_feedback(client, conversation.id) == "positive"


def test_patch_feedback_back_to_neutral(client, insert_conversation):
    conversation = insert_conversation(title="Feedback toggle")
    message = create_assistant_message(conversation.id)
    url = FEEDBACK_URL.format(conversation.id, message.id)

    first = client.patch(url, json={"feedback": "negative"})
    second = client.patch(url, json={"feedback": "neutral"})

    assert first.status_code == 200
    assert second.status_code == 200
    assert fetch_first_message_feedback(client, conversation.id) == "neutral"


def test_patch_feedback_unknown_message_returns_404(client, insert_conversation):
    conversation = insert_conversation(title="Missing")

    response = client.patch(
        FEEDBACK_URL.format(conversation.id, uuid.uuid4()),
        json={"feedback": "positive"},
    )

    assert response.status_code == 404


def test_patch_feedback_message_of_other_conversation_returns_404(
    client, insert_conversation
):
    conversation = insert_conversation(title="Conversation A")
    other_conversation = insert_conversation(title="Conversation B")
    message = create_assistant_message(other_conversation.id)

    response = client.patch(
        FEEDBACK_URL.format(conversation.id, message.id), json={"feedback": "positive"}
    )

    assert response.status_code == 404
    assert fetch_first_message_feedback(client, other_conversation.id) == "neutral"


@pytest.mark.parametrize("body", [{"feedback": "great"}, {}, {"feedback": None}])
def test_patch_feedback_rejects_invalid_body(client, insert_conversation, body):
    conversation = insert_conversation(title="Invalid feedback")
    message = create_assistant_message(conversation.id)

    response = client.patch(FEEDBACK_URL.format(conversation.id, message.id), json=body)

    assert response.status_code == 422
    assert fetch_first_message_feedback(client, conversation.id) == "neutral"
