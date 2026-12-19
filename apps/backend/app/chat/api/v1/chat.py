"""Chat endpoints that run the research agent and stream its output to the web client."""

from collections.abc import AsyncIterator

from fastapi import APIRouter, Response
from fastapi.sse import EventSourceResponse, ServerSentEvent
from langchain_core.runnables import RunnableConfig

from app.agent.factory.agent import AgentDep
from app.chat.schema.chat_request import ChatRequest
from app.ui.ui_message_stream import ui_message_stream
from app.ui.utils.background_stream import stream_from_background_task
from app.ui.utils.last_user_text import last_user_text

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest, response: Response, agent: AgentDep
) -> AsyncIterator[ServerSentEvent]:
    """Run the agent and stream its events as an AI SDK UI message stream."""
    response.headers["x-vercel-ai-ui-message-stream"] = "v1"
    config: RunnableConfig = {"configurable": {"thread_id": request.id}}
    agent_input = {
        "messages": [{"role": "user", "content": last_user_text(request.messages)}]
    }
    agent_events = await agent.astream_events(agent_input, version="v3", config=config)

    async for chunk in stream_from_background_task(ui_message_stream(agent_events)):
        yield ServerSentEvent(data=chunk)

    yield ServerSentEvent(raw_data="[DONE]")
