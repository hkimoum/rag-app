import logging

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.features.ingestion.service.ingestion_service_base import IngestionServiceBase
from app.features.loader.service.document_loader_service_base import (
    DocumentLoaderServiceBase,
)
from app.features.vector_store.pgvector import get_pg_vector_store

logger = logging.getLogger(__name__)


class IngestionService(IngestionServiceBase):
    def __init__(self, loader: DocumentLoaderServiceBase):
        self.loader = loader
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=500, chunk_overlap=100, add_start_index=True
        )
        self.store = get_pg_vector_store()

    def ingest(self, key: str) -> None:
        documents = self.loader.load_document(key=key)
        chunks = self.splitter.split_documents(documents)
        try:
            self.store.add_documents(chunks)
        except Exception:
            # Chunks are inserted one by one, so a failure can leave some behind.
            self.delete(key)
            raise
        logger.info(
            "Ingested %s: %d pages, %d chunks", key, len(documents), len(chunks)
        )

    def delete(self, key: str) -> None:
        self.store.delete(filter={"source": key})
