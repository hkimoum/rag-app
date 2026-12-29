from abc import ABC, abstractmethod
from collections.abc import Iterator

from fastapi import UploadFile


class StorageServiceBase(ABC):
    @abstractmethod
    def upload_file(self, file: UploadFile, file_key: str) -> None:
        pass

    @abstractmethod
    def delete_file(self, file_key: str) -> None:
        pass

    @abstractmethod
    def download_file(self, file_key: str) -> Iterator[bytes]:
        pass
