import logging
import uuid

from fastapi import HTTPException, UploadFile

from app.attachment.model.attachment import Attachment
from app.attachment.repo.attachment_repo import AttachmentRepository
from app.attachment.schema.attachment_create import AttachmentCreate
from app.attachment.schema.attachment_download import AttachmentDownload
from app.attachment.schema.attachment_read import AttachmentRead
from app.attachment.schema.attachment_status import AttachmentStatus
from app.attachment.service.attachment_service_base import AttachmentServiceBase
from app.features.embedding.service.embedding_service_base import (
    EmbeddingServiceBase,
)
from app.features.storage.service.storage_service_base import StorageServiceBase
from common.exception.not_found import NotFoundException
from common.schema.paginated_response import PaginatedResponse

logger = logging.getLogger(__name__)


class AttachmentService(AttachmentServiceBase):
    def __init__(
        self,
        repository: AttachmentRepository,
        storage_service: StorageServiceBase,
        embedding_service: EmbeddingServiceBase,
    ):
        self.repository = repository
        self.storage_service = storage_service
        self.embedding_service = embedding_service

    def get_attachments(
        self, page: int, size: int
    ) -> PaginatedResponse[AttachmentRead]:
        total = self.repository.count_attachments()
        attachments = self.repository.get_attachments(
            offset=(page - 1) * size, limit=size
        )
        return PaginatedResponse[AttachmentRead](
            items=[
                AttachmentRead.model_validate(attachment) for attachment in attachments
            ],
            total=total,
            page=page,
            size=size,
        )

    def download_attachment(self, attachment_id: uuid.UUID) -> AttachmentDownload:
        attachment = self._get_existing(attachment_id)
        return AttachmentDownload(
            title=attachment.title,
            content=self.storage_service.download_file(attachment.storage_key),
        )

    def delete_attachment(self, attachment_id: uuid.UUID) -> None:
        attachment = self._get_existing(attachment_id)
        if attachment.status == AttachmentStatus.EMBEDDING:
            # The running embedding would store chunks for a file that no longer exists.
            raise HTTPException(
                status_code=409, detail="Attachment is still being embedded"
            )
        # Row last: if an earlier step fails it is still listed, so the user can retry.
        self.embedding_service.delete(attachment.storage_key)
        self.storage_service.delete_file(attachment.storage_key)
        self.repository.delete_attachment(attachment)

    def _get_existing(self, attachment_id: uuid.UUID) -> Attachment:
        attachment = self.repository.get_attachment(attachment_id)
        if not attachment:
            raise NotFoundException(f"Attachment {attachment_id} not found")
        return attachment

    def create_attachment(self, file: UploadFile) -> AttachmentRead:
        filename = file.filename
        if not filename or len(filename) > 255:
            raise HTTPException(
                status_code=422,
                detail="Attachment filename must be between 1 and 255 characters",
            )

        attachment_in = AttachmentCreate(title=filename)
        attachment_id = uuid.uuid4()
        storage_key = f"attachments/{attachment_id}"
        try:
            self.storage_service.upload_file(file, storage_key)
            attachment = self.repository.create_attachment(
                attachment_in, attachment_id, storage_key
            )
        except Exception:
            try:
                self.storage_service.delete_file(storage_key)
            except Exception:
                logger.exception(
                    "Failed to clean up uploaded attachment object %s",
                    storage_key,
                )
            raise

        return AttachmentRead.model_validate(attachment)

    def embed_attachment(self, attachment_id: uuid.UUID) -> None:
        """Runs after the response, so a failure is stored as a status, not raised."""
        storage_key = self._get_existing(attachment_id).storage_key
        self.repository.release_connection()
        try:
            self.embedding_service.ingest(storage_key)
        except Exception:
            logger.exception("Failed to embed attachment %s", attachment_id)
            self.repository.update_status(attachment_id, AttachmentStatus.FAILED)
        else:
            self.repository.update_status(attachment_id, AttachmentStatus.EMBEDDED)

    def prepare_retry(self, attachment_id: uuid.UUID) -> AttachmentRead:
        attachment = self._get_existing(attachment_id)
        if not self.repository.claim_failed_attachment(attachment_id):
            raise HTTPException(
                status_code=409, detail="Only a failed attachment can be retried"
            )
        try:
            # A server stopped mid-embedding leaves chunks behind.
            self.embedding_service.delete(attachment.storage_key)
        except Exception:
            self.repository.update_status(attachment_id, AttachmentStatus.FAILED)
            raise
        return AttachmentRead.model_validate(attachment)
