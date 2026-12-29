from collections.abc import Iterator
from dataclasses import dataclass


@dataclass
class AttachmentDownload:
    title: str
    content: Iterator[bytes]
