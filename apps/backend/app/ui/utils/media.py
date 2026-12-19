"""Convert LangChain media content blocks into AI SDK file chunks."""

from typing import Any

DEFAULT_MEDIA_TYPE = "application/octet-stream"


def media_block_to_file_chunk(block: dict[str, Any]) -> dict[str, Any] | None:
    """Build a `file` chunk from a block with a url or base64 data, else None."""
    media_type = block.get("mime_type") or DEFAULT_MEDIA_TYPE
    if block.get("url"):
        return {"type": "file", "url": block["url"], "mediaType": media_type}
    if block.get("base64"):
        data_url = f"data:{media_type};base64,{block['base64']}"
        return {"type": "file", "url": data_url, "mediaType": media_type}
    return None
