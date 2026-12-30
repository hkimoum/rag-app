import asyncio
from collections.abc import AsyncIterator

import pytest

from app.ui.utils.background_stream import stream_from_background_task


def test_source_error_reaches_the_reader_after_its_chunks():
    async def failing_source() -> AsyncIterator[int]:
        yield 1
        yield 2
        raise RuntimeError("model failed")

    received = []

    async def read() -> None:
        async for chunk in stream_from_background_task(failing_source()):
            received.append(chunk)

    with pytest.raises(RuntimeError, match="model failed"):
        asyncio.run(asyncio.wait_for(read(), timeout=5))
    assert received == [1, 2]


def test_source_is_cleaned_up_when_the_reader_stops_with_a_full_buffer():
    closed = []

    async def endless_source() -> AsyncIterator[int]:
        try:
            while True:
                yield 1
        finally:
            await asyncio.sleep(0)
            closed.append(True)

    async def read_one_chunk() -> None:
        stream = stream_from_background_task(endless_source())
        await anext(stream)
        await asyncio.sleep(0.01)
        await stream.aclose()
        await asyncio.sleep(0.01)
        assert closed == [True]

    asyncio.run(asyncio.wait_for(read_one_chunk(), timeout=5))
