from urllib.parse import urlparse

from app.agent.tools.search_result import DocumentPassage, WebResult


def mistral_reference(search_result: WebResult | DocumentPassage) -> dict:
    if "url" in search_result:
        return web_reference(search_result)
    return document_reference(search_result)


def web_reference(web_result: WebResult) -> dict:
    snippets = [web_result["content"]]
    if web_result.get("raw_content"):
        snippets.append(web_result["raw_content"])
    return {
        "url": web_result["url"],
        "title": web_result.get("title") or web_result["url"],
        "snippets": [snippets],
        "description": None,
        "date": web_result.get("published_date"),
        "source": urlparse(web_result["url"]).hostname,
    }


def document_reference(passage: DocumentPassage) -> dict:
    return {
        "url": None,
        "title": passage["title"],
        "snippets": [[passage["content"]]],
        "description": None,
        "date": None,
        "source": passage["file_name"],
    }
