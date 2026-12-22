"""Shape search results like the references Mistral models cite."""

from urllib.parse import urlparse


def mistral_reference(tavily_result: dict) -> dict:
    """Shape one Tavily result like the reference entries Mistral's citations guide describes."""
    passages = [tavily_result["content"]]
    if tavily_result.get("raw_content"):
        passages.append(tavily_result["raw_content"])
    return {
        "url": tavily_result["url"],
        "title": tavily_result.get("title") or tavily_result["url"],
        "snippets": [passages],
        "description": None,
        "date": tavily_result.get("published_date"),
        "source": urlparse(tavily_result["url"]).hostname,
    }
