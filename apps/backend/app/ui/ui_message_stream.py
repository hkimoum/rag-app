"""Stream entry point: LangChain v3 events in, AI SDK UI message chunks out."""

import logging
from collections.abc import AsyncIterable, AsyncIterator
from typing import Any

from app.ui.mapper import Chunk, UIMessageStreamMapper

logger = logging.getLogger(__name__)


async def ui_message_stream(
    events: AsyncIterable[dict[str, Any]],
) -> AsyncIterator[Chunk]:
    """Yield UI message chunks for an event stream, closing the message even on failure."""
    mapper = UIMessageStreamMapper()
    try:
        async for event in events:
            for chunk in mapper.map(event):
                yield chunk
    except Exception as error:
        logger.exception("agent stream failed")
        yield {"type": "error", "errorText": str(error)}
    for chunk in mapper.finish():
        yield chunk
