from typing import Literal

from langchain.tools import tool
from tavily import TavilyClient

from app.agent.tools.reference_ids import shared_reference_ids
from app.agent.tools.search_result import WebResult
from core.config import settings


@tool
def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
) -> dict[str, WebResult]:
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
    return {
        str(next(shared_reference_ids)): {
            "url": tavily_result["url"],
            "title": tavily_result.get("title"),
            "content": tavily_result["content"],
            "raw_content": tavily_result.get("raw_content"),
            "published_date": tavily_result.get("published_date"),
        }
        for tavily_result in response["results"]
    }
