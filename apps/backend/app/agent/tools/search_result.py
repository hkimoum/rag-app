from typing import TypedDict


class WebResult(TypedDict):
    url: str
    title: str | None
    content: str
    raw_content: str | None
    published_date: str | None


class DocumentPassage(TypedDict):
    attachment_id: str
    file_name: str
    title: str
    content: str
