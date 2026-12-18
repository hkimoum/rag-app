"""The `internet_search` tool the research agent calls."""

import itertools
from typing import Literal

from tavily import TavilyClient

from core.config import settings

# from app.utils.mistral_reference import mistral_reference

reference_ids = itertools.count()


def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
) -> dict[str, dict]:
    """Run a web search. Results are keyed by the integer id that answers cite as a reference.

    Ids never repeat across searches, so parallel searches in one answer stay distinguishable.
    """
    tavily_client = TavilyClient(api_key=settings.TAVILY_API_KEY.get_secret_value())
    response = tavily_client.search(
        query,
        max_results=max_results,
        include_raw_content=include_raw_content,
        topic=topic,
    )
    return response
    # return {
    #     str(next(reference_ids)): mistral_reference(tavily_result)
    #     for tavily_result in response["results"]
    # }
