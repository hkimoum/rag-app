import uuid
from collections.abc import AsyncIterator

from fastapi import APIRouter, Response
from fastapi.sse import EventSourceResponse, ServerSentEvent

from app.agent.factory.agent import AgentDep
from app.chat.schema.chat_request import ChatRequest
from app.chat.utils.answer_trace import answer_trace, traced_agent_config
from app.message.schema.assistant_message_create import AssistantMessageCreate
from app.message.schema.message_metadata import MessageMetadata
from app.message.service.message_service_dep import MessageServiceDep
from app.ui.mapper import UIMessageStreamMapper
from app.ui.ui_message_builder import UIMessageBuilder
from app.ui.ui_message_stream import ui_message_stream
from app.ui.utils.background_stream import stream_from_background_task
from app.ui.utils.last_user_message import last_user_parts, last_user_text

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest,
    response: Response,
    agent: AgentDep,
    message_service: MessageServiceDep,
) -> AsyncIterator[ServerSentEvent]:
    """Run the agent and stream its events as an AI SDK UI message stream."""
    response.headers["x-vercel-ai-ui-message-stream"] = "v1"
    conversation_id = uuid.UUID(request.id)
    user_text = last_user_text(request.messages)
    agent_input = {"messages": [{"role": "user", "content": user_text}]}
    message_service.create_user_message(
        conversation_id, user_text, last_user_parts(request.messages)
    )

    assistant_message_id = uuid.uuid4()
    mapper = UIMessageStreamMapper(str(assistant_message_id))
    assistant_message_builder = UIMessageBuilder()

    try:
        with answer_trace(conversation_id, assistant_message_id, user_text) as trace:
            agent_events = await agent.astream_events(
                agent_input,
                version="v3",
                config=traced_agent_config(conversation_id, trace),
            )
            try:
                async for chunk in stream_from_background_task(
                    ui_message_stream(agent_events, mapper)
                ):
                    assistant_message_builder.add(chunk)
                    yield ServerSentEvent(data=chunk)
            finally:
                trace.update(output=assistant_message_builder.text)

        yield ServerSentEvent(raw_data="[DONE]")
    finally:
        if assistant_message_builder.parts:
            message_service.create_assistant_message(
                conversation_id,
                AssistantMessageCreate(
                    content=assistant_message_builder.text,
                    metadata_=MessageMetadata.from_usage(
                        mapper.model_name, mapper.usage
                    ),
                    parts=assistant_message_builder.parts,
                ),
                message_id=assistant_message_id,
            )
