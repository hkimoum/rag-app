from app.ui.mapper import UIMessageStreamMapper


def message_start_event(run_id: str) -> dict:
    return {
        "method": "messages",
        "params": {
            "namespace": [],
            "data": [
                {"event": "message-start", "role": "ai", "id": run_id, "metadata": {}},
                {},
            ],
        },
    }


def test_start_chunk_uses_given_message_id_not_langchain_id():
    mapper = UIMessageStreamMapper("4f9c2a1e-0000-4000-8000-000000000001")

    chunks = mapper.map(message_start_event("lc_run--abc"))

    assert chunks[0] == {
        "type": "start",
        "messageId": "4f9c2a1e-0000-4000-8000-000000000001",
    }


def test_second_model_call_does_not_restart_message():
    mapper = UIMessageStreamMapper("id-1")
    mapper.map(message_start_event("lc_run--a"))

    chunks = mapper.map(message_start_event("lc_run--b"))

    assert all(chunk["type"] != "start" for chunk in chunks)
