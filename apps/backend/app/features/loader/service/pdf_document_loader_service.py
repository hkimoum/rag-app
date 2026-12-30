from tempfile import NamedTemporaryFile

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

from app.features.loader.service.document_loader_service_base import (
    DocumentLoaderServiceBase,
)
from app.features.storage.service.storage_service_base import StorageServiceBase


class PdfDocumentLoaderService(DocumentLoaderServiceBase):
    def __init__(self, storage: StorageServiceBase):
        self.storage = storage

    def load_document(self, key: str) -> list[Document]:
        # delete_on_close=False: Windows can't reopen a file that is still open
        with NamedTemporaryFile(suffix=".pdf", delete_on_close=False) as pdf_file:
            for chunk in self.storage.download_file(key):
                pdf_file.write(chunk)
            pdf_file.close()
            documents = PyPDFLoader(pdf_file.name).load()
        for document in documents:
            document.metadata["source"] = key
        return documents
