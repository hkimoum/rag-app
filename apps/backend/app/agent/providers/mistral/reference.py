"""Shape search results like the references Mistral models cite."""

from urllib.parse import urlparse


def mistral_reference(search_result: dict) -> dict:
    """Shape a web result or document passage like the entries in Mistral's citations guide."""
    passages = [search_result["content"]]
    if search_result.get("raw_content"):
        passages.append(search_result["raw_content"])
    # Uploaded documents have no public address, so they go without a url.
    url = search_result.get("url")
    return {
        "url": url,
        "title": search_result.get("title") or url,
        "snippets": [passages],
        "description": None,
        "date": search_result.get("published_date"),
        "source": urlparse(url).hostname if url else search_result["file_name"],
    }
