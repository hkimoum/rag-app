from abc import ABC, abstractmethod

from langchain_core.documents import Document


class DocumentLoaderServiceBase(ABC):
    @abstractmethod
    def load_document(self, key: str) -> list[Document]:
        pass
