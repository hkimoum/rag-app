from abc import ABC, abstractmethod


class IngestionServiceBase(ABC):
    @abstractmethod
    def ingest(self, key: str) -> None:
        pass

    @abstractmethod
    def delete(self, key: str) -> None:
        pass
