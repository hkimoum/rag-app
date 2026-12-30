from langchain_core.documents import Document

from app.features.reranker.cross_encoder import get_cross_encoder_reranker
from app.features.retrieval.service.retrieval_service_base import RetrievalServiceBase
from app.features.vector_store.pgvector import get_pg_vector_store


class RetrievalService(RetrievalServiceBase):
    def __init__(self) -> None:
        self.store = get_pg_vector_store()
        self.reranker = get_cross_encoder_reranker()

    def retrieve(self, query: str) -> list[Document]:
        candidates = self.store.similarity_search(query, k=20)
        return list(self.reranker.compress_documents(query=query, documents=candidates))
