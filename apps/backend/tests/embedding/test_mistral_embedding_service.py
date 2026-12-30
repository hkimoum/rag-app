import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding

from app.features.embedding.service import mistral_embedding_service
from app.features.loader.service.document_loader_service_base import (
    DocumentLoaderServiceBase,
)


class FakeLoader(DocumentLoaderServiceBase):
    def load_document(self, key: str) -> list[Document]:
        return [
            Document(
                page_content=f"{key} page {page}",
                metadata={"source": key, "page": page},
            )
            for page in range(2)
        ]


@pytest.fixture
def embedding_service(monkeypatch):
    monkeypatch.setattr(
        mistral_embedding_service,
        "MistralAIEmbeddings",
        lambda api_key, model: DeterministicFakeEmbedding(size=1024),
    )
    mistral_embedding_service.get_shared_vector_store.cache_clear()
    yield mistral_embedding_service.MistralEmbeddingService(FakeLoader())
    mistral_embedding_service.get_shared_vector_store.cache_clear()


def test_retrieved_chunks_keep_their_source_page_and_position(embedding_service):
    embedding_service.ingest("attachments/kept")

    chunks = embedding_service.retrieve("page")

    assert sorted(chunk.metadata["page"] for chunk in chunks) == [0, 1]
    assert chunks[0].metadata["source"] == "attachments/kept"
    assert chunks[0].metadata["start_index"] == 0


def test_failed_ingest_leaves_no_chunks(embedding_service, monkeypatch):
    add_documents = embedding_service.store.add_documents

    def fail_after_first_chunk(chunks):
        add_documents(chunks[:1])
        raise RuntimeError("connection lost")

    monkeypatch.setattr(
        embedding_service.store, "add_documents", fail_after_first_chunk
    )

    with pytest.raises(RuntimeError, match="connection lost"):
        embedding_service.ingest("attachments/failed")

    assert embedding_service.retrieve("page") == []


def test_delete_removes_only_the_chunks_of_the_given_key(embedding_service):
    embedding_service.ingest("attachments/removed")
    embedding_service.ingest("attachments/kept")

    embedding_service.delete("attachments/removed")

    sources = [chunk.metadata["source"] for chunk in embedding_service.retrieve("page")]
    assert sources == ["attachments/kept", "attachments/kept"]


def test_delete_of_an_unknown_key_changes_nothing(embedding_service):
    embedding_service.ingest("attachments/kept")

    embedding_service.delete("attachments/unknown")

    assert len(embedding_service.retrieve("page")) == 2
