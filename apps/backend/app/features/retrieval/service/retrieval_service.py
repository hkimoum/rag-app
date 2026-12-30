from langchain_core.documents import Document

from app.features.retrieval.service.retrieval_service_base import RetrievalServiceBase
from app.features.vector_store.pgvector import get_pg_vector_store


class RetrievalService(RetrievalServiceBase):
    def __init__(self) -> None:
        self.store = get_pg_vector_store()

    def retrieve(self, query: str) -> list[Document]:
        return self.store.similarity_search(query)
