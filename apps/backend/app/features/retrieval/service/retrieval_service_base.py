from abc import ABC, abstractmethod

from langchain_core.documents import Document


class RetrievalServiceBase(ABC):
    @abstractmethod
    def retrieve(self, query: str) -> list[Document]:
        pass
