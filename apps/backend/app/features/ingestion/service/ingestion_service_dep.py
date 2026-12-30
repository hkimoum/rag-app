from typing import Annotated

from fastapi import Depends

from app.features.ingestion.service.ingestion_service import IngestionService
from app.features.ingestion.service.ingestion_service_base import IngestionServiceBase
from app.features.loader.service.document_loader_service_dep import (
    DocumentLoaderServiceDep,
)


def get_ingestion_service(loader: DocumentLoaderServiceDep) -> IngestionServiceBase:
    return IngestionService(loader)


IngestionServiceDep = Annotated[IngestionServiceBase, Depends(get_ingestion_service)]
