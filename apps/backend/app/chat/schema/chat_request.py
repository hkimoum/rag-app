"""Request schema for the chat endpoints."""

from pydantic import BaseModel


class ChatRequest(BaseModel):
    """Body posted by the AI SDK `useChat` transport."""

    messages: list[dict]
