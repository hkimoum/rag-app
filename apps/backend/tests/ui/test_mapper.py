from langchain_core.language_models._compat_bridge import chunks_to_events
from langchain_core.messages import AIMessageChunk
from langchain_core.outputs import ChatGenerationChunk
from langchain_mistralai.chat_models import _convert_chunk_to_message_chunk

from app.ui.mapper import UIMessageStreamMapper
from app.ui.ui_message_builder import UIMessageBuilder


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


def test_document_search_adds_one_source_per_document():
    mapper = UIMessageStreamMapper("id-1")
    passage = {"attachment_id": "a-1", "file_name": "handbook.pdf", "content": "text"}
    tool_finished = {
        "method": "tools",
        "params": {
            "namespace": [],
            "data": {
                "event": "tool-finished",
                "tool_call_id": "call-1",
                "output": {"content": {"0": passage, "1": passage}},
            },
        },
    }

    chunks = mapper.map(tool_finished)

    assert [chunk for chunk in chunks if chunk["type"].startswith("source")] == [
        {
            "type": "source-document",
            "sourceId": "a-1",
            "mediaType": "application/pdf",
            "title": "handbook.pdf",
        }
    ]


def test_citation_keeps_its_place_between_the_streamed_text():
    # Deltas as Mistral streams them, run through LangChain's own conversion.
    deltas = [
        {"role": "assistant", "content": ""},
        {"content": "The parrot is **Zanzibar**"},
        {
            "content": [
                {"type": "reference", "reference_ids": [7, 8]},
                {"type": "text", "text": "."},
            ]
        },
        {"content": " Offices close"},
        {"content": " early."},
    ]
    index, index_type, chunks = -1, "", []
    for delta in deltas:
        message, index, index_type = _convert_chunk_to_message_chunk(
            {"choices": [{"delta": delta}]}, AIMessageChunk, index, index_type, None
        )
        chunks.append(ChatGenerationChunk(message=message))
    mapper, builder = UIMessageStreamMapper("id-1"), UIMessageBuilder()

    for payload in chunks_to_events(iter(chunks)):
        event = {"method": "messages", "params": {"namespace": [], "data": [payload]}}
        for chunk in mapper.map(event):
            builder.add(chunk)

    text_parts = [part for part in builder.parts if part["type"] == "text"]
    assert [
        (part["text"], part.get("providerMetadata", {})) for part in text_parts
    ] == [
        ("The parrot is **Zanzibar**", {}),
        ("", {"mistral": {"referenceIds": [7, 8]}}),
        (". Offices close early.", {}),
    ]
