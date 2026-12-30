import os
import uuid
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from testcontainers.community.postgres import PostgresContainer

BACKEND_DIR = Path(__file__).resolve().parents[1]
postgres = PostgresContainer(
    "pgvector/pgvector:pg18", password="test-only", dbname="rag_app_test", driver=None
)


def pytest_configure(config: pytest.Config) -> None:
    postgres.start()
    os.environ["DATABASE_URL"] = postgres.get_connection_url()
    os.environ["ALLOWED_ORIGINS"] = '["http://localhost:3000"]'
    os.environ["S3_ENDPOINT_URL"] = "http://localhost:9000"
    os.environ["S3_ACCESS_KEY_ID"] = "test-access-key"
    os.environ["S3_SECRET_ACCESS_KEY"] = "test-secret-key"
    os.environ["S3_BUCKET_NAME"] = "test-bucket"
    os.environ["S3_REGION"] = "us-east-1"
    os.environ["LANGFUSE_SECRET_KEY"] = "test-secret-key"
    os.environ["LANGFUSE_PUBLIC_KEY"] = "test-public-key"
    os.environ["LANGFUSE_TRACING_ENABLED"] = "false"
    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")


def pytest_unconfigure(config: pytest.Config) -> None:
    postgres.stop()


@pytest.fixture(autouse=True)
def empty_tables() -> None:
    from sqlalchemy import make_url, text

    from core.database import engine

    test_database = make_url(postgres.get_connection_url())
    target = (engine.url.host, engine.url.port, engine.url.database)
    expected = (test_database.host, test_database.port, test_database.database)
    if target != expected:
        pytest.exit(
            f"Refusing to TRUNCATE {target}: not the test container {expected}",
            returncode=1,
        )

    with engine.begin() as connection:
        connection.execute(
            text("TRUNCATE attachment, document_chunk, message, conversation")
        )


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from app.features.ingestion.service.ingestion_service_base import (
        IngestionServiceBase,
    )
    from app.features.ingestion.service.ingestion_service_dep import (
        get_ingestion_service,
    )
    from main import app

    class NoopIngestionService(IngestionServiceBase):
        def ingest(self, key: str) -> None:
            pass

        def delete(self, key: str) -> None:
            pass

    app.dependency_overrides[get_ingestion_service] = NoopIngestionService
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_ingestion_service, None)


@pytest.fixture
def read_committed_conversation() -> Callable:
    from sqlmodel import Session

    from app.conversation.model.conversation import Conversation
    from core.database import engine

    def read(conversation_id: str | uuid.UUID) -> Conversation | None:
        with Session(engine) as session:
            return session.get(Conversation, uuid.UUID(str(conversation_id)))

    return read


@pytest.fixture
def insert_conversation() -> Callable:
    from sqlmodel import Session

    from app.conversation.model.conversation import Conversation
    from core.database import engine
    from utils.utc_datetime import get_datetime_utc

    def insert(
        title: str = "Seeded",
        description: str = "seed row",
        created_at: datetime | None = None,
    ) -> Conversation:
        timestamp = created_at or get_datetime_utc()
        conversation = Conversation(
            title=title,
            description=description,
            created_at=timestamp,
            updated_at=timestamp,
        )
        with Session(engine) as session:
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
        return conversation

    return insert


@pytest.fixture
def run_sql() -> Callable:
    from sqlalchemy import text

    from core.database import engine

    def run(statement: str, **params) -> None:
        with engine.begin() as connection:
            connection.execute(text(statement), params)

    return run
