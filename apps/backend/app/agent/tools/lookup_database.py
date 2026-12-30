"""The `lookup_database` tool the research agent calls to search uploaded documents."""

from collections.abc import Callable

from app.features.embedding.service.embedding_service_base import (
    EmbeddingServiceBase,
)


def make_lookup_database(
    embedding_service: EmbeddingServiceBase,
) -> Callable[[str], list[dict]]:
    """Bind the embedding service into the tool, since agent tools get no FastAPI injection."""

    def lookup_database(query: str) -> list[dict]:
        """Search the user's uploaded documents for passages relevant to the query."""
        passages = embedding_service.retrieve(query)
        if len(passages) == 0:
            return [
                {
                    "message": "Seems like the database is empty, no passages were retrieved"
                }
            ]
        return [
            {"content": document.page_content, "metadata": document.metadata}
            for document in passages
        ]

    return lookup_database
