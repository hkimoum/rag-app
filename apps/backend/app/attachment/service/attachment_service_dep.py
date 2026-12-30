from typing import Annotated

from fastapi import Depends

from app.attachment.repo.attachment_repo import AttachmentRepositoryDep
from app.attachment.service.attachment_service import AttachmentService
from app.attachment.service.attachment_service_base import AttachmentServiceBase
from app.features.ingestion.service.ingestion_service_dep import IngestionServiceDep
from app.features.storage.service.storage_service_dep import StorageServiceDep


def get_attachment_service(
    repository: AttachmentRepositoryDep,
    storage_service: StorageServiceDep,
    ingestion_service: IngestionServiceDep,
) -> AttachmentServiceBase:
    return AttachmentService(repository, storage_service, ingestion_service)


AttachmentServiceDep = Annotated[AttachmentServiceBase, Depends(get_attachment_service)]
