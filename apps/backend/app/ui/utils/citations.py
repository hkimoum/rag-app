"""Read the citation markers a model puts in its answer."""

from typing import Any


def cited_reference_ids(text_block: dict[str, Any]) -> list[int]:
    """Numbers of the search results a text block cites; Mistral sends them as citation extras."""
    reference_ids: list[int] = []
    for annotation in text_block.get("annotations", []):
        if annotation.get("type") == "citation":
            reference_ids.extend(annotation.get("extras", {}).get("reference_ids", []))
    return reference_ids
