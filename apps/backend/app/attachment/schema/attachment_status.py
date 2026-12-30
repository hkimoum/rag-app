from enum import StrEnum


class AttachmentStatus(StrEnum):
    """Where a stored file stands on its way to being searchable by the agent."""

    EMBEDDING = "embedding"
    EMBEDDED = "embedded"
    FAILED = "failed"
