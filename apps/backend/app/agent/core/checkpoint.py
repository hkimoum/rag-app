from typing import Annotated

from fastapi import Depends
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.types import Checkpointer

from core.config import settings

db_url = str(settings.DATABASE_URL).replace("postgresql+psycopg://", "postgresql://", 1)


async def get_checkpointer():
    async with AsyncPostgresSaver.from_conn_string(db_url) as checkpointer:
        await checkpointer.setup()
        yield checkpointer


CheckpointerDep = Annotated[Checkpointer, Depends(get_checkpointer)]
