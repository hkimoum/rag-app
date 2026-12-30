import uuid
from abc import ABC, abstractmethod

from fastapi import UploadFile

from app.attachment.schema.attachment_download import AttachmentDownload
from app.attachment.schema.attachment_read import AttachmentRead
from common.schema.paginated_response import PaginatedResponse


class AttachmentServiceBase(ABC):
    @abstractmethod
    def get_attachments(
        self, page: int, size: int
    ) -> PaginatedResponse[AttachmentRead]:
        pass

    @abstractmethod
    def download_attachment(self, attachment_id: uuid.UUID) -> AttachmentDownload:
        pass

    @abstractmethod
    def delete_attachment(self, attachment_id: uuid.UUID) -> None:
        pass

    @abstractmethod
    def create_attachment(self, file: UploadFile) -> AttachmentRead:
        pass

    @abstractmethod
    def embed_attachment(self, attachment_id: uuid.UUID) -> None:
        pass

    @abstractmethod
    def prepare_retry(self, attachment_id: uuid.UUID) -> AttachmentRead:
        pass
