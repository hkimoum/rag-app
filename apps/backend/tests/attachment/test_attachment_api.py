from sqlmodel import Session, select

from app.attachment.model.attachment import Attachment
from app.features.storage.service.storage_service_base import StorageServiceBase
from app.features.storage.service.storage_service_dep import get_storage_service
from core.database import engine


class InMemoryStorageService(StorageServiceBase):
    def __init__(self):
        self.uploaded = []

    def upload_file(self, file, file_key: str) -> None:
        self.uploaded.append((file_key, file.filename, file.file.read()))

    def delete_file(self, file_key: str) -> None:
        pass

    def download_file(self, file_key: str):
        return None


def test_post_attachment_uploads_file_and_persists_metadata(client):
    storage_service = InMemoryStorageService()
    client.app.dependency_overrides[get_storage_service] = lambda: storage_service

    try:
        response = client.post(
            "/api/v1/attachments/",
            files={"file": ("notes.txt", b"attachment bytes", "text/plain")},
        )
    finally:
        client.app.dependency_overrides.pop(get_storage_service, None)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["title"] == "notes.txt"
    assert "storage_key" not in data
    assert storage_service.uploaded == [
        (f"attachments/{data['id']}", "notes.txt", b"attachment bytes")
    ]

    with Session(engine) as session:
        attachment = session.exec(
            select(Attachment).where(Attachment.id == data["id"])
        ).one()

    assert attachment.title == "notes.txt"
    assert attachment.storage_key == f"attachments/{data['id']}"
