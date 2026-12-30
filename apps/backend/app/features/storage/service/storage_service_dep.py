from typing import Annotated

from fastapi import Depends

from app.features.storage.s3.client import S3ClientDep
from app.features.storage.service.s3_storage_service import S3StorageService
from app.features.storage.service.storage_service_base import StorageServiceBase
from core.config import settings


def get_storage_service(s3_client: S3ClientDep) -> StorageServiceBase:
    return S3StorageService(s3_client, settings.S3_BUCKET_NAME)


StorageServiceDep = Annotated[StorageServiceBase, Depends(get_storage_service)]
