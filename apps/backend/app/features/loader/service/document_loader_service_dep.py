from typing import Annotated

from fastapi import Depends

from app.features.loader.service.document_loader_service_base import (
    DocumentLoaderServiceBase,
)
from app.features.loader.service.pdf_document_loader_service import (
    PdfDocumentLoaderService,
)
from app.features.storage.service.storage_service_dep import StorageServiceDep


def get_document_loader_service(
    storage: StorageServiceDep,
) -> DocumentLoaderServiceBase:
    return PdfDocumentLoaderService(storage)


DocumentLoaderServiceDep = Annotated[
    DocumentLoaderServiceBase, Depends(get_document_loader_service)
]
