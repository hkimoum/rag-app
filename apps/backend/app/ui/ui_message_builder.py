"""Fold AI SDK UI message chunks into `UIMessage.parts`, the way `useChat` does on the client.

The parts are what gets stored, so a reloaded conversation renders exactly what was streamed.
Deltas and preliminary tool outputs only matter while streaming and are folded away.
"""

from typing import Any

from app.ui.mapper import Chunk

UIMessagePart = dict[str, Any]


class UIMessageBuilder:
    """Collects the parts of one assistant message: call `add` for every streamed chunk."""

    def __init__(self) -> None:
        self.parts: list[UIMessagePart] = []
        self.streaming_text_parts: dict[tuple[str, str], UIMessagePart] = {}
        self.tool_parts: dict[str, UIMessagePart] = {}
        self.data_parts: dict[tuple[str, str], UIMessagePart] = {}

    @property
    def text(self) -> str:
        """All text parts joined, as the frontend merges them for display."""
        return "".join(part["text"] for part in self.parts if part["type"] == "text")

    def add(self, chunk: Chunk) -> None:
        """Fold one streamed chunk into the parts; chunks that only matter live are ignored."""
        chunk_type = chunk["type"]
        if chunk_type == "start-step":
            self.parts.append({"type": "step-start"})
        elif chunk_type.startswith(("text-", "reasoning-")):
            self._add_text_chunk(chunk)
        elif chunk_type.startswith(("tool-input-", "tool-output-")):
            self._add_tool_chunk(chunk)
        elif chunk_type in {"source-url", "source-document", "file"}:
            self.parts.append(dict(chunk))
        elif chunk_type.startswith("data-") and not chunk.get("transient"):
            self._add_data_chunk(chunk)

    def _add_text_chunk(self, chunk: Chunk) -> None:
        part_type, _, event = chunk["type"].partition("-")
        streaming_key = (part_type, chunk["id"])
        if event == "start":
            part = {"type": part_type, "text": "", "state": "streaming"}
            self.streaming_text_parts[streaming_key] = part
            self.parts.append(part)
        elif event == "delta":
            self.streaming_text_parts[streaming_key]["text"] += chunk["delta"]
        elif event == "end":
            part = self.streaming_text_parts.pop(streaming_key)
            part["state"] = "done"
            if "providerMetadata" in chunk:
                part["providerMetadata"] = chunk["providerMetadata"]

    def _add_tool_chunk(self, chunk: Chunk) -> None:
        chunk_type = chunk["type"]
        tool_call_id = chunk["toolCallId"]
        if chunk_type == "tool-input-start":
            self._start_tool_part(chunk)
            return
        part = self.tool_parts.get(tool_call_id)
        if part is None:
            return
        if chunk_type == "tool-input-available":
            part.update(state="input-available", input=chunk.get("input"))
        elif chunk_type == "tool-input-error":
            part.update(
                state="output-error",
                input=chunk.get("input"),
                errorText=chunk["errorText"],
            )
        elif chunk_type == "tool-output-available" and not chunk.get("preliminary"):
            part.update(state="output-available", output=chunk.get("output"))
        elif chunk_type == "tool-output-error":
            part.update(state="output-error", errorText=chunk["errorText"])

    def _start_tool_part(self, chunk: Chunk) -> None:
        part: UIMessagePart = {
            "type": f"tool-{chunk['toolName']}",
            "toolCallId": chunk["toolCallId"],
            "state": "input-streaming",
            "input": None,
        }
        if chunk.get("providerExecuted"):
            part["providerExecuted"] = True
        self.tool_parts[chunk["toolCallId"]] = part
        self.parts.append(part)

    def _add_data_chunk(self, chunk: Chunk) -> None:
        part = {key: value for key, value in chunk.items() if key != "transient"}
        if "id" not in chunk:
            self.parts.append(part)
            return
        # `useChat` replaces a data part that has the same type and id, so a plan updates in place.
        data_key = (chunk["type"], chunk["id"])
        existing_part = self.data_parts.get(data_key)
        if existing_part is None:
            self.data_parts[data_key] = part
            self.parts.append(part)
        else:
            existing_part.clear()
            existing_part.update(part)
