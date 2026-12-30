import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding

from app.features.ingestion.service.ingestion_service import IngestionService
from app.features.loader.service.document_loader_service_base import (
    DocumentLoaderServiceBase,
)
from app.features.retrieval.service.retrieval_service import RetrievalService
from app.features.vector_store import pgvector


class FakeLoader(DocumentLoaderServiceBase):
    def load_document(self, key: str) -> list[Document]:
        return [
            Document(
                page_content=f"{key} page {page}",
                metadata={"source": key, "page": page},
            )
            for page in range(2)
        ]


@pytest.fixture(autouse=True)
def fake_embedding_model(monkeypatch):
    monkeypatch.setattr(
        pgvector,
        "MistralAIEmbeddings",
        lambda api_key, model: DeterministicFakeEmbedding(size=1024),
    )
    pgvector.get_pg_vector_store.cache_clear()
    yield
    pgvector.get_pg_vector_store.cache_clear()


@pytest.fixture
def ingestion_service(fake_embedding_model):
    return IngestionService(FakeLoader())


@pytest.fixture
def retrieval_service(fake_embedding_model):
    return RetrievalService()


def test_retrieved_chunks_keep_their_source_page_and_position(
    ingestion_service, retrieval_service
):
    ingestion_service.ingest("attachments/kept")

    chunks = retrieval_service.retrieve("page")

    assert sorted(chunk.metadata["page"] for chunk in chunks) == [0, 1]
    assert chunks[0].metadata["source"] == "attachments/kept"
    assert chunks[0].metadata["start_index"] == 0


def test_failed_ingest_leaves_no_chunks(
    ingestion_service, retrieval_service, monkeypatch
):
    add_documents = ingestion_service.store.add_documents

    def fail_after_first_chunk(chunks):
        add_documents(chunks[:1])
        raise RuntimeError("connection lost")

    monkeypatch.setattr(
        ingestion_service.store, "add_documents", fail_after_first_chunk
    )

    with pytest.raises(RuntimeError, match="connection lost"):
        ingestion_service.ingest("attachments/failed")

    assert retrieval_service.retrieve("page") == []


def test_delete_removes_only_the_chunks_of_the_given_key(
    ingestion_service, retrieval_service
):
    ingestion_service.ingest("attachments/removed")
    ingestion_service.ingest("attachments/kept")

    ingestion_service.delete("attachments/removed")

    sources = [chunk.metadata["source"] for chunk in retrieval_service.retrieve("page")]
    assert sources == ["attachments/kept", "attachments/kept"]


def test_delete_of_an_unknown_key_changes_nothing(ingestion_service, retrieval_service):
    ingestion_service.ingest("attachments/kept")

    ingestion_service.delete("attachments/unknown")

    assert len(retrieval_service.retrieve("page")) == 2
