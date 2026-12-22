"""Chat endpoints that run the research agent and stream its output to the web client."""

import uuid
from collections.abc import AsyncIterator

from fastapi import APIRouter, Response
from fastapi.sse import EventSourceResponse, ServerSentEvent
from langchain_core.messages.ai import AIMessage
from langchain_core.runnables import RunnableConfig

from app.agent.factory.agent import AgentDep
from app.chat.schema.chat_request import ChatRequest
from app.message.schema.message_metadata import MessageMetadata
from app.message.service.message_service_dep import MessageServiceDep
from app.ui.mapper import UIMessageStreamMapper
from app.ui.ui_message_stream import ui_message_stream
from app.ui.utils.background_stream import stream_from_background_task
from app.ui.utils.last_user_text import last_user_text

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest,
    response: Response,
    agent: AgentDep,
    messageSerivce: MessageServiceDep,
) -> AsyncIterator[ServerSentEvent]:
    """Run the agent and stream its events as an AI SDK UI message stream."""
    response.headers["x-vercel-ai-ui-message-stream"] = "v1"
    config: RunnableConfig = {"configurable": {"thread_id": request.id}}
    user_message = last_user_text(request.messages)
    agent_input = {"messages": [{"role": "user", "content": user_message}]}
    messageSerivce.create_user_message(uuid.UUID(request.id), user_message)
    agent_events = await agent.astream_events(agent_input, version="v3", config=config)

    mapper = UIMessageStreamMapper()

    try:
        async for chunk in stream_from_background_task(
            ui_message_stream(agent_events, mapper)
        ):
            yield ServerSentEvent(data=chunk)

        yield ServerSentEvent(raw_data="[DONE]")
    finally:
        state = await agent.aget_state(config)
        messages = state.values.get("messages", [])
        last_ai = (
            messages[-1] if messages and isinstance(messages[-1], AIMessage) else None
        )
        if last_ai:
            content = last_ai.content[0]
            if content["type"] == "text":
                messageSerivce.create_assistant_message(
                    uuid.UUID(request.id),
                    content["text"],
                    metadata=MessageMetadata.from_usage(mapper.model_name, mapper.usage),
                )
