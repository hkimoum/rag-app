"""Read the most recent user message out of the AI SDK messages the client sends."""

# A user message only carries these parts; anything else from the client is not trusted or stored.
USER_PART_TYPES = {"text", "file"}


def last_user_parts(messages: list[dict]) -> list[dict]:
    """Return the text and file parts of the most recent user message."""
    for message in reversed(messages):
        if message.get("role") == "user":
            return [
                part
                for part in message.get("parts", [])
                if isinstance(part, dict) and part.get("type") in USER_PART_TYPES
            ]
    return []


def last_user_text(messages: list[dict]) -> str:
    """Join the text parts of the most recent user message."""
    text_parts = [
        part.get("text", "")
        for part in last_user_parts(messages)
        if part.get("type") == "text"
    ]
    return "".join(text_parts)
