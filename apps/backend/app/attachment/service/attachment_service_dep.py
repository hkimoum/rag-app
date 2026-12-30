from typing import Annotated

from fastapi import Depends

from app.attachment.repo.attachment_repo import AttachmentRepositoryDep
from app.attachment.service.attachment_service import AttachmentService
from app.attachment.service.attachment_service_base import AttachmentServiceBase
from app.features.embedding.service.embedding_service_dep import EmbeddingServiceDep
from app.features.storage.service.storage_service_dep import StorageServiceDep


def get_attachment_service(
    repository: AttachmentRepositoryDep,
    storage_service: StorageServiceDep,
    embedding_service: EmbeddingServiceDep,
) -> AttachmentServiceBase:
    return AttachmentService(repository, storage_service, embedding_service)


AttachmentServiceDep = Annotated[AttachmentServiceBase, Depends(get_attachment_service)]
