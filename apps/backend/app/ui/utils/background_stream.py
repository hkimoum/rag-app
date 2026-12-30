import asyncio
from collections.abc import AsyncIterable, AsyncIterator

MAX_BUFFERED_CHUNKS = 64


async def stream_from_background_task[Chunk](
    source: AsyncIterable[Chunk],
) -> AsyncIterator[Chunk]:
    """Yield the chunks of `source`, which runs in its own task, and cancel that task when the reader stops.

    A response generator is cancelled inside the web framework's cancel scope, where every `await`
    is cancelled again. Cleanup of the work behind `source` (closing a provider connection) never
    completes there. A separate task is cancelled once and cleans up normally.
    """
    queue: asyncio.Queue[Chunk] = asyncio.Queue(maxsize=MAX_BUFFERED_CHUNKS)

    async def fill_queue() -> None:
        try:
            async for chunk in source:
                await queue.put(chunk)
        finally:
            queue.shutdown()

    source_task = asyncio.create_task(fill_queue())
    try:
        while True:
            try:
                next_chunk = await queue.get()
            except asyncio.QueueShutDown:
                break
            yield next_chunk
        await source_task
    finally:
        source_task.cancel()
