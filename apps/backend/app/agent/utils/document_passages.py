"""Connect the passages found by a document search to the files they come from."""

from langchain_core.documents import Document
from sqlmodel import Session

from app.attachment.model.attachment import Attachment
from app.attachment.repo.attachment_repo import AttachmentRepository
from core.database import engine


def attachments_by_storage_key(passages: list[Document]) -> dict[str, Attachment]:
    storage_keys = {passage.metadata["source"] for passage in passages}
    # Own session: parallel tool calls run in threads and cannot share the request's one.
    with Session(engine) as session:
        attachments = AttachmentRepository(session).get_by_storage_keys(storage_keys)
    return {attachment.storage_key: attachment for attachment in attachments}


def passage_search_result(passage: Document, attachment: Attachment) -> dict:
    # The loader counts pages from 0.
    page_number = passage.metadata["page"] + 1
    return {
        "attachment_id": str(attachment.id),
        "file_name": attachment.title,
        "title": f"{attachment.title}, page {page_number}",
        "content": passage.page_content,
    }
