"""Run a stream in its own task so cancelling the reader reliably cancels the work behind it."""

import asyncio
from collections.abc import AsyncIterable, AsyncIterator
from dataclasses import dataclass

MAX_BUFFERED_CHUNKS = 64
STREAM_ENDED = object()


@dataclass
class StreamFailure:
    """Carries an exception from the background task to the reader."""

    error: Exception


async def stream_from_background_task[Chunk](
    source: AsyncIterable[Chunk],
) -> AsyncIterator[Chunk]:
    """Yield the chunks of `source`, which runs in its own task, and cancel that task when the reader stops.

    A response generator is cancelled inside the web framework's cancel scope, where every `await`
    is cancelled again. Cleanup of the work behind `source` (closing a provider connection) never
    completes there. A separate task is cancelled once and cleans up normally.
    """
    queue: asyncio.Queue[Chunk | StreamFailure | object] = asyncio.Queue(
        maxsize=MAX_BUFFERED_CHUNKS
    )

    async def fill_queue() -> None:
        try:
            async for chunk in source:
                await queue.put(chunk)
            await queue.put(STREAM_ENDED)
        except Exception as error:  # noqa: BLE001 - any failure is re-raised to the consumer
            await queue.put(StreamFailure(error))

    source_task = asyncio.create_task(fill_queue())
    try:
        while True:
            next_chunk = await queue.get()
            if next_chunk is STREAM_ENDED:
                break
            if isinstance(next_chunk, StreamFailure):
                raise next_chunk.error
            yield next_chunk
    finally:
        source_task.cancel()
