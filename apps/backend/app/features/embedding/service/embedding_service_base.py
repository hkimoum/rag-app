from abc import ABC, abstractmethod

from langchain_core.documents import Document


class EmbeddingServiceBase(ABC):
    @abstractmethod
    def ingest(self, key: str) -> None:
        pass

    @abstractmethod
    def delete(self, key: str) -> None:
        pass

    @abstractmethod
    def retrieve(self, query: str) -> list[Document]:
        pass
