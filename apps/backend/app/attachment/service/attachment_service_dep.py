from typing import Annotated

from fastapi import Depends

from app.attachment.repo.attachment_repo import AttachmentRepositoryDep
from app.attachment.service.attachment_service import AttachmentService
from app.features.storage.service.storage_service_dep import StorageServiceDep


def get_attachment_service(
    repository: AttachmentRepositoryDep,
    storage_service: StorageServiceDep,
) -> AttachmentService:
    return AttachmentService(repository, storage_service)


AttachmentServiceDep = Annotated[AttachmentService, Depends(get_attachment_service)]
