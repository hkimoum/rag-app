from langchain_core.documents import Document
from langfuse import observe

from app.features.reranker.cross_encoder import get_cross_encoder_reranker
from app.features.retrieval.service.retrieval_service_base import RetrievalServiceBase
from app.features.vector_store.pgvector import get_pg_vector_store
from core.tracing import langfuse


class RetrievalService(RetrievalServiceBase):
    def __init__(self) -> None:
        self.store = get_pg_vector_store()
        self.reranker = get_cross_encoder_reranker()

    def retrieve(self, query: str) -> list[Document]:
        candidates = self.search(query)
        return self.rerank(query, candidates)

    @observe(name="retrieve-passages", as_type="retriever", capture_input=False)
    def search(self, query: str) -> list[Document]:
        langfuse.update_current_span(input=query)
        return self.store.similarity_search(query, k=20)

    @observe(name="rerank-passages", capture_input=False)
    def rerank(self, query: str, candidates: list[Document]) -> list[Document]:
        langfuse.update_current_span(
            input=query, metadata={"candidates": len(candidates)}
        )
        return list(self.reranker.compress_documents(query=query, documents=candidates))
