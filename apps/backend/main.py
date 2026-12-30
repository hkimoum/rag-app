from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session

from app.attachment.repo.attachment_repo import AttachmentRepository
from app.router import register_routers
from common.exception import register_exception_handlers
from core.config import settings
from core.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Embeddings run in this process, so none can still be running at startup.
    with Session(engine) as session:
        AttachmentRepository(session).fail_interrupted_embeddings()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_routers(app)
register_exception_handlers(app)
