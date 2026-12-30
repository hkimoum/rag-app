import json
from uuid import uuid4

from langchain_core.documents import Document
from langchain_core.messages import ToolMessage
from sqlmodel import Session

from app.agent.providers.mistral.middleware import to_mistral_references
from app.agent.tools.lookup_database import make_lookup_database
from app.attachment.model.attachment import Attachment
from core.database import engine


class FoundPassages:
    def __init__(self, *passages: Document):
        self.passages = list(passages)

    def retrieve(self, query: str) -> list[Document]:
        return self.passages


def passage(storage_key: str, page: int) -> Document:
    return Document(
        page_content=f"text of page {page}",
        metadata={"source": storage_key, "page": page},
    )


def insert_attachment(title: str) -> Attachment:
    attachment_id = uuid4()
    attachment = Attachment(
        id=attachment_id, title=title, storage_key=f"attachments/{attachment_id}"
    )
    with Session(engine, expire_on_commit=False) as session:
        session.add(attachment)
        session.commit()
    return attachment


def tool_message(content: object, name: str = "lookup_database") -> ToolMessage:
    return ToolMessage(json.dumps(content), name=name, tool_call_id="call-1")


def test_passages_are_numbered_and_named_after_their_file_and_page():
    attachment = insert_attachment("handbook.pdf")
    key = attachment.storage_key
    lookup_database = make_lookup_database(
        FoundPassages(passage(key, 0), passage(key, 4))
    )

    first, second = lookup_database.invoke("q"), lookup_database.invoke("q")

    assert [found["title"] for found in first.values()] == [
        "handbook.pdf, page 1",
        "handbook.pdf, page 5",
    ]
    assert all(found["attachment_id"] == str(attachment.id) for found in first.values())
    assert len(first.keys() | second.keys()) == 4


def test_passages_of_a_missing_attachment_are_left_out():
    lookup_database = make_lookup_database(FoundPassages(passage("attachments/x", 0)))

    assert (
        lookup_database.invoke("q")
        == "No passages were found in the uploaded documents."
    )


def test_document_passages_reach_mistral_as_references():
    attachment = insert_attachment("handbook.pdf")
    lookup_database = make_lookup_database(
        FoundPassages(passage(attachment.storage_key, 0))
    )
    message = tool_message(lookup_database.invoke("q"))

    (reference,) = json.loads(to_mistral_references(message).content).values()

    assert reference == {
        "url": None,
        "title": "handbook.pdf, page 1",
        "snippets": [["text of page 0"]],
        "description": None,
        "date": None,
        "source": "handbook.pdf",
    }


def test_web_results_still_reach_mistral_as_references():
    found = {"3": {"url": "https://example.com/a", "title": "A", "content": "text"}}
    message = tool_message(found, name="internet_search")

    reference = json.loads(to_mistral_references(message).content)["3"]

    assert reference["url"] == "https://example.com/a"
    assert reference["source"] == "example.com"


def test_results_saved_before_references_existed_are_left_alone():
    message = tool_message([{"content": "old", "metadata": {}}])

    assert to_mistral_references(message) is message
