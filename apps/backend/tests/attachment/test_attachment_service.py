import uuid
from io import BytesIO

import pytest
from fastapi import UploadFile

from app.attachment.model.attachment import Attachment
from app.attachment.schema.attachment_status import AttachmentStatus
from app.attachment.service.attachment_service import AttachmentService
from app.features.embedding.service.embedding_service_base import (
    EmbeddingServiceBase,
)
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


class NoopEmbeddingService(EmbeddingServiceBase):
    def ingest(self, key: str) -> None:
        pass

    def delete(self, key: str) -> None:
        pass

    def retrieve(self, query: str):
        return []


class FailingAttachmentRepository:
    def create_attachment(self, attachment_in, attachment_id, storage_key):
        raise RuntimeError("database write failed")


class FailingUploadStorageService(InMemoryStorageService):
    def upload_file(self, file, file_key: str) -> None:
        self.uploaded_keys.append(file_key)
        raise RuntimeError("storage upload failed")


def test_database_failure_deletes_uploaded_object():
    storage_service = InMemoryStorageService()
    service = AttachmentService(
        FailingAttachmentRepository(), storage_service, NoopEmbeddingService()
    )
    upload = UploadFile(file=BytesIO(b"payload"), filename="notes.txt")

    with pytest.raises(RuntimeError, match="database write failed"):
        service.create_attachment(upload)

    assert len(storage_service.uploaded_keys) == 1
    assert storage_service.deleted_keys == storage_service.uploaded_keys


def test_storage_failure_attempts_to_delete_object():
    storage_service = FailingUploadStorageService()
    service = AttachmentService(
        FailingAttachmentRepository(), storage_service, NoopEmbeddingService()
    )
    upload = UploadFile(file=BytesIO(b"payload"), filename="notes.txt")

    with pytest.raises(RuntimeError, match="storage upload failed"):
        service.create_attachment(upload)

    assert len(storage_service.uploaded_keys) == 1
    assert storage_service.deleted_keys == storage_service.uploaded_keys


class SingleAttachmentRepository:
    def __init__(self, attachment: Attachment):
        self.attachment = attachment

    def get_attachment(self, attachment_id: uuid.UUID) -> Attachment | None:
        return self.attachment

    def delete_attachment(self, attachment: Attachment) -> None:
        self.attachment = None


class RecordingEmbeddingService(NoopEmbeddingService):
    def __init__(self):
        self.deleted_keys = []

    def delete(self, key: str) -> None:
        self.deleted_keys.append(key)


class FailingDeleteEmbeddingService(NoopEmbeddingService):
    def delete(self, key: str) -> None:
        raise RuntimeError("chunk delete failed")


class FailingDeleteStorageService(InMemoryStorageService):
    def delete_file(self, file_key: str) -> None:
        raise RuntimeError("file delete failed")


def test_delete_removes_chunks_file_and_row():
    attachment = Attachment(
        title="notes.pdf",
        storage_key="attachments/notes",
        status=AttachmentStatus.EMBEDDED,
    )
    repository = SingleAttachmentRepository(attachment)
    storage_service = InMemoryStorageService()
    embedding_service = RecordingEmbeddingService()
    service = AttachmentService(repository, storage_service, embedding_service)

    service.delete_attachment(attachment.id)

    assert embedding_service.deleted_keys == ["attachments/notes"]
    assert storage_service.deleted_keys == ["attachments/notes"]
    assert repository.attachment is None


def test_failed_chunk_delete_keeps_file_and_row():
    attachment = Attachment(
        title="notes.pdf",
        storage_key="attachments/notes",
        status=AttachmentStatus.EMBEDDED,
    )
    repository = SingleAttachmentRepository(attachment)
    storage_service = InMemoryStorageService()
    service = AttachmentService(
        repository, storage_service, FailingDeleteEmbeddingService()
    )

    with pytest.raises(RuntimeError, match="chunk delete failed"):
        service.delete_attachment(attachment.id)

    assert storage_service.deleted_keys == []
    assert repository.attachment is attachment


def test_failed_file_delete_keeps_row_so_the_delete_can_be_retried():
    attachment = Attachment(
        title="notes.pdf",
        storage_key="attachments/notes",
        status=AttachmentStatus.EMBEDDED,
    )
    repository = SingleAttachmentRepository(attachment)
    service = AttachmentService(
        repository, FailingDeleteStorageService(), NoopEmbeddingService()
    )

    with pytest.raises(RuntimeError, match="file delete failed"):
        service.delete_attachment(attachment.id)

    assert repository.attachment is attachment
