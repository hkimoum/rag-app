from typing import Any


def cited_reference_ids(text_block: dict[str, Any]) -> list[int]:
    reference_ids: list[int] = []
    for annotation in text_block.get("annotations", []):
        if annotation.get("type") == "citation":
            reference_ids.extend(annotation.get("extras", {}).get("reference_ids", []))
    return reference_ids
