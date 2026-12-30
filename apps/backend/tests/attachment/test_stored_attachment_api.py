from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.attachment.model.attachment import Attachment
from app.attachment.schema.attachment_status import AttachmentStatus
from app.features.storage.service.storage_service_dep import get_storage_service
from core.database import engine


class StoredFiles:
    def __init__(self):
        self.deleted_keys = []

    def delete_file(self, file_key: str) -> None:
        self.deleted_keys.append(file_key)

    def download_file(self, file_key: str):
        return iter([b"content of ", file_key.encode()])


@pytest.fixture
def insert_attachment():
    def insert(title: str, day: int = 1) -> str:
        attachment_id = uuid4()
        timestamp = datetime(2026, 1, day, tzinfo=UTC)
        with Session(engine) as session:
            session.add(
                Attachment(
                    id=attachment_id,
                    title=title,
                    storage_key=f"attachments/{attachment_id}",
                    status=AttachmentStatus.EMBEDDED,
                    created_at=timestamp,
                    updated_at=timestamp,
                )
            )
            session.commit()
        return str(attachment_id)

    return insert


@pytest.fixture
def stored_files(client):
    storage_service = StoredFiles()
    client.app.dependency_overrides[get_storage_service] = lambda: storage_service
    yield storage_service
    client.app.dependency_overrides.pop(get_storage_service, None)


def test_list_attachments_newest_first_and_paginated(client, insert_attachment):
    for day in (1, 3, 2):
        insert_attachment(f"day-{day}.txt", day)

    first = client.get("/api/v1/attachments/?page=1&size=2").json()["data"]
    second = client.get("/api/v1/attachments/?page=2&size=2").json()["data"]

    assert [row["title"] for row in first["items"]] == ["day-3.txt", "day-2.txt"]
    assert [row["title"] for row in second["items"]] == ["day-1.txt"]
    assert first["total"] == 3
    assert "storage_key" not in first["items"][0]


def test_download_streams_content_under_original_name(
    client, insert_attachment, stored_files
):
    attachment_id = insert_attachment('r\u00e9sum\u00e9 "v1"\r\n.html')

    response = client.get(f"/api/v1/attachments/{attachment_id}/download")

    assert response.status_code == 200
    assert response.content == f"content of attachments/{attachment_id}".encode()
    assert response.headers["content-type"] == "application/octet-stream"
    assert response.headers["content-disposition"] == (
        "attachment; filename*=utf-8''r%C3%A9sum%C3%A9%20%22v1%22%0D%0A.html"
    )


def test_download_unknown_attachment_returns_404(client, stored_files):
    response = client.get(f"/api/v1/attachments/{uuid4()}/download")

    assert response.status_code == 404


def test_delete_removes_stored_file_and_row(client, insert_attachment, stored_files):
    attachment_id = insert_attachment("notes.txt")
    kept_id = insert_attachment("kept.txt")

    response = client.delete(f"/api/v1/attachments/{attachment_id}")

    assert response.status_code == 200
    assert stored_files.deleted_keys == [f"attachments/{attachment_id}"]
    listed = client.get("/api/v1/attachments/").json()["data"]["items"]
    assert [row["id"] for row in listed] == [kept_id]


def test_delete_unknown_attachment_returns_404(client, stored_files):
    response = client.delete(f"/api/v1/attachments/{uuid4()}")

    assert response.status_code == 404
    assert stored_files.deleted_keys == []


def test_failed_file_deletion_keeps_attachment_listed(
    client, insert_attachment, stored_files, monkeypatch
):
    def fail(file_key: str) -> None:
        raise RuntimeError("storage unavailable")

    attachment_id = insert_attachment("notes.txt")
    monkeypatch.setattr(stored_files, "delete_file", fail)

    failing_client = TestClient(client.app, raise_server_exceptions=False)
    response = failing_client.delete(f"/api/v1/attachments/{attachment_id}")

    assert response.status_code == 500
    listed = client.get("/api/v1/attachments/").json()["data"]["items"]
    assert [row["id"] for row in listed] == [attachment_id]
