import pytest
from langchain.agents import create_agent
from langchain_core.language_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from app.agent.factory.agent import get_agent


@pytest.fixture
def agent(client):
    model = GenericFakeChatModel(messages=iter([AIMessage("The office is open.")]))
    client.app.dependency_overrides[get_agent] = lambda: create_agent(model)
    yield
    client.app.dependency_overrides.pop(get_agent, None)


def test_answer_is_streamed_and_saved(client, agent, insert_conversation):
    conversation_id = str(insert_conversation().id)
    question = {"role": "user", "parts": [{"type": "text", "text": "Is it open?"}]}

    response = client.post(
        "/api/v1/chat", json={"id": conversation_id, "messages": [question]}
    )

    assert response.text.rstrip().endswith("data: [DONE]")
    messages = client.get(f"/api/v1/conversations/{conversation_id}/messages").json()
    assert [message["content"] for message in messages["data"]] == [
        "Is it open?",
        "The office is open.",
    ]
