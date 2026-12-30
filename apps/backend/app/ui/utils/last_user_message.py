PART_TYPES_ALLOWED_FROM_CLIENT = {"text", "file"}


def last_user_parts(messages: list[dict]) -> list[dict]:
    for message in reversed(messages):
        if message.get("role") == "user":
            return [
                part
                for part in message.get("parts", [])
                if isinstance(part, dict)
                and part.get("type") in PART_TYPES_ALLOWED_FROM_CLIENT
            ]
    return []


def last_user_text(messages: list[dict]) -> str:
    text_parts = [
        part.get("text", "")
        for part in last_user_parts(messages)
        if part.get("type") == "text"
    ]
    return "".join(text_parts)
