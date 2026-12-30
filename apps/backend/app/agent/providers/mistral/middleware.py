"""Middleware that shapes search tool results the way Mistral models expect to cite them."""

import json
from collections.abc import Awaitable, Callable

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import AnyMessage, ToolMessage

from app.agent.providers.mistral.reference import mistral_reference

SEARCH_TOOLS = {"internet_search", "lookup_database"}


def to_mistral_references(message: AnyMessage) -> AnyMessage:
    """Reshape one search tool result into Mistral references; leave any other message alone."""
    if not isinstance(message, ToolMessage) or message.name not in SEARCH_TOOLS:
        return message
    if not isinstance(message.content, str):
        return message
    try:
        search_results = json.loads(message.content)
    except json.JSONDecodeError:  # e.g. a tool error message, not search results
        return message
    if not isinstance(search_results, dict):
        return message
    references = {
        reference_id: mistral_reference(search_result)
        for reference_id, search_result in search_results.items()
    }
    return message.model_copy(
        update={"content": json.dumps(references, ensure_ascii=False)}
    )


class MistralReferenceMiddleware(AgentMiddleware):
    """Converts search results for the model on each call, leaving the saved conversation untouched."""

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        return handler(
            request.override(
                messages=[
                    to_mistral_references(message) for message in request.messages
                ]
            )
        )

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ) -> ModelResponse:
        return await handler(
            request.override(
                messages=[
                    to_mistral_references(message) for message in request.messages
                ]
            )
        )
