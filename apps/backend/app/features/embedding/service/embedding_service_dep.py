from typing import Annotated

from fastapi import Depends

from app.features.embedding.service.embedding_service_base import (
    EmbeddingServiceBase,
)
from app.features.embedding.service.mistral_embedding_service import (
    MistralEmbeddingService,
)
from app.features.loader.service.document_loader_service_dep import (
    DocumentLoaderServiceDep,
)


def get_embedding_service(loader: DocumentLoaderServiceDep) -> EmbeddingServiceBase:
    return MistralEmbeddingService(loader)


EmbeddingServiceDep = Annotated[EmbeddingServiceBase, Depends(get_embedding_service)]
