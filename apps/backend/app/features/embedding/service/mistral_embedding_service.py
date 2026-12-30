import logging
from functools import lru_cache

from langchain_core.documents import Document
from langchain_mistralai import MistralAIEmbeddings
from langchain_postgres import PGEngine, PGVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy import make_url

from app.features.embedding.service.embedding_service_base import (
    EmbeddingServiceBase,
)
from app.features.loader.service.document_loader_service_base import (
    DocumentLoaderServiceBase,
)
from core.config import settings

logger = logging.getLogger(__name__)


# The service is built per request, but the store owns a connection pool, so share one.
@lru_cache
def get_vector_store() -> PGVectorStore:
    database_url = make_url(str(settings.DATABASE_URL)).set(
        drivername="postgresql+asyncpg"
    )
    return PGVectorStore.create_sync(
        engine=PGEngine.from_connection_string(database_url, pool_pre_ping=True),
        embedding_service=MistralAIEmbeddings(
            api_key=settings.MISTRAL_API_KEY, model="mistral-embed"
        ),
        table_name="document_chunk",
        metadata_columns=["source"],
    )


class MistralEmbeddingService(EmbeddingServiceBase):
    def __init__(self, loader: DocumentLoaderServiceBase):
        self.loader = loader
        self.store = get_vector_store()
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=500, chunk_overlap=100, add_start_index=True
        )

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

    def retrieve(self, query: str) -> list[Document]:
        return self.store.similarity_search(query)
