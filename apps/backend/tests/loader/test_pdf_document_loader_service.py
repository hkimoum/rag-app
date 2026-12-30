from io import BytesIO

from pypdf import PdfWriter

from app.features.loader.service.pdf_document_loader_service import (
    PdfDocumentLoaderService,
)


class FakeStorage:
    def __init__(self, content: bytes):
        self.content = content

    def download_file(self, file_key: str):
        yield self.content[:10]
        yield self.content[10:]


def build_pdf(page_count: int) -> bytes:
    writer = PdfWriter()
    for _ in range(page_count):
        writer.add_blank_page(width=200, height=200)
    buffer = BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def test_loads_one_document_per_page_with_storage_key_as_source():
    loader = PdfDocumentLoaderService(FakeStorage(build_pdf(page_count=2)))

    documents = loader.load_document("attachments/generated-id")

    assert len(documents) == 2
    assert all(
        document.metadata["source"] == "attachments/generated-id"
        for document in documents
    )
