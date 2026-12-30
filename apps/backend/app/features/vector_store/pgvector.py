from functools import lru_cache

from langchain_mistralai import MistralAIEmbeddings
from langchain_postgres import PGEngine, PGVectorStore
from sqlalchemy import make_url

from core.config import settings


@lru_cache
def get_pg_vector_store() -> PGVectorStore:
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
