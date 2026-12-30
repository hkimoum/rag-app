from collections.abc import Callable

from app.agent.tools.reference_ids import shared_reference_ids
from app.agent.tools.search_result import DocumentPassage
from app.agent.utils.document_passages import (
    attachments_by_storage_key,
    passage_search_result,
)
from app.features.embedding.service.embedding_service_base import (
    EmbeddingServiceBase,
)


def make_lookup_database(
    embedding_service: EmbeddingServiceBase,
) -> Callable[[str], dict[str, DocumentPassage] | str]:
    def lookup_database(query: str) -> dict[str, DocumentPassage] | str:
        """Search the user's uploaded documents for passages relevant to the query.

        Passages are keyed by the integer id that answers cite as a reference.
        """
        passages = embedding_service.retrieve(query)
        attachments = attachments_by_storage_key(passages)
        cited_passages = {
            str(next(shared_reference_ids)): passage_search_result(
                passage, attachments[passage.metadata["source"]]
            )
            for passage in passages
            if passage.metadata["source"] in attachments
        }
        return cited_passages or "No passages were found in the uploaded documents."

    return lookup_database
