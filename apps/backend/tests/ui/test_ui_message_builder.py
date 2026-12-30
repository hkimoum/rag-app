from app.ui.ui_message_builder import UIMessageBuilder

SEARCH_TURN = [
    {"type": "start", "messageId": "run-1"},
    {"type": "start-step"},
    {"type": "tool-input-start", "toolCallId": "call_1", "toolName": "web_search"},
    {
        "type": "tool-input-available",
        "toolCallId": "call_1",
        "toolName": "web_search",
        "input": {"query": "q"},
    },
    {
        "type": "data-search-status",
        "id": "search",
        "data": [{"content": "search", "status": "in_progress"}],
    },
    {
        "type": "tool-output-available",
        "toolCallId": "call_1",
        "output": "par",
        "preliminary": True,
    },
    {
        "type": "tool-output-available",
        "toolCallId": "call_1",
        "output": "partial results",
    },
    {
        "type": "source-url",
        "sourceId": "https://a.dev",
        "url": "https://a.dev",
        "title": "A",
    },
    {"type": "finish-step"},
    {"type": "data-progress", "data": {"step": 2}, "transient": True},
    {"type": "start-step"},
    {"type": "reasoning-start", "id": "0"},
    {"type": "reasoning-delta", "id": "0", "delta": "thinking"},
    {"type": "reasoning-end", "id": "0"},
    {"type": "text-start", "id": "1"},
    {"type": "text-delta", "id": "1", "delta": "The "},
    {"type": "text-delta", "id": "1", "delta": "answer"},
    {"type": "text-end", "id": "1"},
    {
        "type": "data-search-status",
        "id": "search",
        "data": [{"content": "search", "status": "completed"}],
    },
    {"type": "message-metadata", "messageMetadata": {"model": "m"}},
    {"type": "finish-step"},
    {"type": "finish", "finishReason": "stop"},
]


def test_builder_folds_a_search_turn_into_ui_message_parts():
    builder = UIMessageBuilder()
    for chunk in SEARCH_TURN:
        builder.add(chunk)

    assert builder.parts == [
        {"type": "step-start"},
        {
            "type": "tool-web_search",
            "toolCallId": "call_1",
            "state": "output-available",
            "input": {"query": "q"},
            "output": "partial results",
        },
        {
            "type": "data-search-status",
            "id": "search",
            "data": [{"content": "search", "status": "completed"}],
        },
        {
            "type": "source-url",
            "sourceId": "https://a.dev",
            "url": "https://a.dev",
            "title": "A",
        },
        {"type": "step-start"},
        {"type": "reasoning", "text": "thinking", "state": "done"},
        {"type": "text", "text": "The answer", "state": "done"},
    ]
    assert builder.text == "The answer"


def test_builder_keeps_tool_errors():
    builder = UIMessageBuilder()
    builder.add(
        {"type": "tool-input-start", "toolCallId": "call_2", "toolName": "fetch"}
    )
    builder.add(
        {
            "type": "tool-input-available",
            "toolCallId": "call_2",
            "toolName": "fetch",
            "input": {},
        }
    )
    builder.add(
        {"type": "tool-output-error", "toolCallId": "call_2", "errorText": "timeout"}
    )

    assert builder.parts == [
        {
            "type": "tool-fetch",
            "toolCallId": "call_2",
            "state": "output-error",
            "input": {},
            "errorText": "timeout",
        }
    ]
