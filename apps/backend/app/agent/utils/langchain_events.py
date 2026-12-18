"""Read values out of LangChain v3 stream events."""

from typing import Any


def event_payload(event_data: Any) -> dict[str, Any]:
    """Return the payload dict; `messages` events carry `(payload, run_metadata)`."""
    payload = event_data[0] if isinstance(event_data, (tuple, list)) else event_data
    return payload if isinstance(payload, dict) else {}
