from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.attachment.model.attachment import Attachment
from app.attachment.schema.attachment_status import AttachmentStatus
from app.features.embedding.service.embedding_service_base import (
    EmbeddingServiceBase,
)
from app.features.embedding.service.embedding_service_dep import (
    get_embedding_service,
)
from app.features.storage.service.storage_service_dep import get_storage_service
from core.database import engine

ATTACHMENTS_URL = "/api/v1/attachments/"


class FakeStorage:
    def __init__(self):
        self.deleted_keys = []

    def upload_file(self, file, file_key: str) -> None:
        pass

    def delete_file(self, file_key: str) -> None:
        self.deleted_keys.append(file_key)


class FakeEmbeddingService(EmbeddingServiceBase):
    def __init__(self):
        self.calls = []
        self.is_broken = False

    def ingest(self, key: str) -> None:
        self.calls.append(("ingest", key))
        if self.is_broken:
            raise RuntimeError("Mistral is unavailable")

    def delete(self, key: str) -> None:
        self.calls.append(("delete", key))

    def retrieve(self, query: str) -> list:
        return []


@pytest.fixture
def storage(client):
    fake = FakeStorage()
    client.app.dependency_overrides[get_storage_service] = lambda: fake
    yield fake
    client.app.dependency_overrides.pop(get_storage_service, None)


@pytest.fixture
def embedding(client):
    fake = FakeEmbeddingService()
    client.app.dependency_overrides[get_embedding_service] = lambda: fake
    return fake


def insert_attachment(status: AttachmentStatus) -> str:
    attachment_id = uuid4()
    with Session(engine) as session:
        session.add(
            Attachment(
                id=attachment_id,
                title="notes.pdf",
                storage_key=f"attachments/{attachment_id}",
                status=status,
            )
        )
        session.commit()
    return str(attachment_id)


def listed_statuses(client) -> list[str]:
    rows = client.get(ATTACHMENTS_URL).json()["data"]["items"]
    return [row["status"] for row in rows]


def upload(client) -> dict:
    files = {"file": ("notes.pdf", b"content", "application/pdf")}
    return client.post(ATTACHMENTS_URL, files=files).json()["data"]


def test_upload_answers_embedding_then_becomes_embedded(client, storage, embedding):
    assert upload(client)["status"] == "embedding"

    assert listed_statuses(client) == ["embedded"]


def test_failed_embedding_keeps_the_file(client, storage, embedding):
    embedding.is_broken = True

    upload(client)

    assert listed_statuses(client) == ["failed"]
    assert storage.deleted_keys == []


def test_retry_clears_old_chunks_then_embeds_again(client, storage, embedding):
    attachment_id = insert_attachment(AttachmentStatus.FAILED)
    key = f"attachments/{attachment_id}"

    response = client.post(f"{ATTACHMENTS_URL}{attachment_id}/retry")

    assert response.json()["data"]["status"] == "embedding"
    assert embedding.calls == [("delete", key), ("ingest", key)]
    assert listed_statuses(client) == ["embedded"]


@pytest.mark.parametrize(
    "status", [AttachmentStatus.EMBEDDING, AttachmentStatus.EMBEDDED]
)
def test_retry_is_refused_unless_embedding_failed(client, storage, embedding, status):
    attachment_id = insert_attachment(status)

    response = client.post(f"{ATTACHMENTS_URL}{attachment_id}/retry")

    assert response.status_code == 409
    assert embedding.calls == []


def test_retry_of_an_unknown_attachment_returns_404(client, storage, embedding):
    response = client.post(f"{ATTACHMENTS_URL}{uuid4()}/retry")

    assert response.status_code == 404


def test_retry_that_cannot_clear_chunks_can_be_retried(
    client, storage, embedding, monkeypatch
):
    def fail(key: str) -> None:
        raise RuntimeError("database unavailable")

    attachment_id = insert_attachment(AttachmentStatus.FAILED)
    monkeypatch.setattr(embedding, "delete", fail)

    failing_client = TestClient(client.app, raise_server_exceptions=False)
    response = failing_client.post(f"{ATTACHMENTS_URL}{attachment_id}/retry")

    assert response.status_code == 500
    assert listed_statuses(client) == ["failed"]


def test_delete_is_refused_while_embedding(client, storage, embedding):
    attachment_id = insert_attachment(AttachmentStatus.EMBEDDING)

    response = client.delete(f"{ATTACHMENTS_URL}{attachment_id}")

    assert response.status_code == 409
    assert listed_statuses(client) == ["embedding"]


def test_startup_marks_interrupted_embeddings_as_failed(client):
    insert_attachment(AttachmentStatus.EMBEDDING)

    with TestClient(client.app) as restarted_client:
        assert listed_statuses(restarted_client) == ["failed"]
