from io import BytesIO

import pytest
from fastapi import UploadFile

from app.attachment.service.attachment_service import AttachmentService
from app.features.storage.service.storage_service_base import StorageServiceBase


class InMemoryStorageService(StorageServiceBase):
    def __init__(self):
        self.uploaded_keys = []
        self.deleted_keys = []

    def upload_file(self, file, file_key: str) -> None:
        self.uploaded_keys.append(file_key)

    def delete_file(self, file_key: str) -> None:
        self.deleted_keys.append(file_key)

    def download_file(self, file_key: str):
        return None


class FailingAttachmentRepository:
    def create_attachment(self, attachment_in, attachment_id, storage_key):
        raise RuntimeError("database write failed")


class FailingUploadStorageService(InMemoryStorageService):
    def upload_file(self, file, file_key: str) -> None:
        self.uploaded_keys.append(file_key)
        raise RuntimeError("storage upload failed")


def test_database_failure_deletes_uploaded_object():
    storage_service = InMemoryStorageService()
    service = AttachmentService(FailingAttachmentRepository(), storage_service)
    upload = UploadFile(file=BytesIO(b"payload"), filename="notes.txt")

    with pytest.raises(RuntimeError, match="database write failed"):
        service.create_attachment(upload)

    assert len(storage_service.uploaded_keys) == 1
    assert storage_service.deleted_keys == storage_service.uploaded_keys


def test_storage_failure_attempts_to_delete_object():
    storage_service = FailingUploadStorageService()
    service = AttachmentService(FailingAttachmentRepository(), storage_service)
    upload = UploadFile(file=BytesIO(b"payload"), filename="notes.txt")

    with pytest.raises(RuntimeError, match="storage upload failed"):
        service.create_attachment(upload)

    assert len(storage_service.uploaded_keys) == 1
    assert storage_service.deleted_keys == storage_service.uploaded_keys
