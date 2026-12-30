from pydantic import BaseModel


class ChatRequest(BaseModel):
    """Body posted by the AI SDK `useChat` transport."""

    id: str
    messages: list[dict]
