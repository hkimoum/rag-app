"""Helpers for AI SDK UI messages sent by the client."""


def last_user_text(messages: list[dict]) -> str:
    """Join the text parts of the most recent user message."""
    for message in reversed(messages):
        if message.get("role") == "user":
            text_parts = [
                part.get("text", "")
                for part in message.get("parts", [])
                if part.get("type") == "text"
            ]
            return "".join(text_parts)
    return ""
