"""Middleware that puts today's date in the agent's system message."""

from collections.abc import Awaitable, Callable
from datetime import date

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import SystemMessage


def system_message_with_date(system_message: SystemMessage | None) -> SystemMessage:
    """Append today's date to the system message, keeping the agent's existing instructions."""
    content_blocks = list(system_message.content_blocks) if system_message else []
    today = date.today().strftime("%A, %B %d, %Y")
    content_blocks.append({"type": "text", "text": f"\n\nCurrent date: {today}"})
    return SystemMessage(content_blocks=content_blocks)


class CurrentDateMiddleware(AgentMiddleware):
    """Tells the model today's date on every model call, so a long-running server never goes stale."""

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
