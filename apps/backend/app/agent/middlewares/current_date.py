from collections.abc import Awaitable, Callable
from datetime import date

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import SystemMessage


def system_message_with_date(system_message: SystemMessage | None) -> SystemMessage:
    content_blocks = list(system_message.content_blocks) if system_message else []
    today = date.today().strftime("%A, %B %d, %Y")
    content_blocks.append({"type": "text", "text": f"\n\nCurrent date: {today}"})
    return SystemMessage(content_blocks=content_blocks)


class CurrentDateMiddleware(AgentMiddleware):
    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        return handler(
            request.override(
                system_message=system_message_with_date(request.system_message)
            )
        )

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ) -> ModelResponse:
        return await handler(
            request.override(
                system_message=system_message_with_date(request.system_message)
            )
        )
