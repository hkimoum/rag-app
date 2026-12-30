"""Turn a LangChain tool result into plain JSON for the UI."""

import json
from typing import Any


def tool_message_content(tool_output: Any) -> Any:
    """Unwrap a ToolMessage (or dict) and JSON-decode string content."""
    if hasattr(tool_output, "content"):
        content = tool_output.content
    elif isinstance(tool_output, dict):
        content = tool_output.get("content", tool_output)
    else:
        content = tool_output

    if isinstance(content, str):
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass
    return content


def tool_message_failed(tool_output: Any) -> bool:
    """True when the tool result carries `status == "error"`."""
    status = getattr(tool_output, "status", None)
    if status is None and isinstance(tool_output, dict):
        status = tool_output.get("status")
    return status == "error"


def references_from_tool_content(content: Any) -> dict[int, dict[str, str]]:
    """Find Mistral-style references, `{"<id>": {"url", "title", ...}}`, in a decoded tool result."""
    if not isinstance(content, dict):
        return {}
    return {
        int(reference_id): {
            "url": reference["url"],
            "title": reference.get("title") or reference["url"],
        }
        for reference_id, reference in content.items()
        if reference_id.isdigit()
        and isinstance(reference, dict)
        and isinstance(reference.get("url"), str)
    }


def documents_from_tool_content(content: Any) -> dict[str, str]:
    """Find the uploaded documents in a decoded tool result, as file names by attachment id."""
    if not isinstance(content, dict):
        return {}
    return {
        reference["attachment_id"]: reference["file_name"]
        for reference in content.values()
        if isinstance(reference, dict) and "attachment_id" in reference
    }
