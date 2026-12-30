"""Translate LangChain v3 stream events into Vercel AI SDK UI message stream chunks.

LangChain: protocol v3 (experimental). Vercel: `UIMessageChunk` in the `ai` package (v7).

One agent run becomes ONE assistant message. Each model call is a step
(`start-step` / `finish-step`), so tool loops render as a single message.
"""

import base64
from typing import Any

from app.agent.utils.langchain_events import event_payload
from app.ui.utils.citations import cited_reference_ids
from app.ui.utils.media import media_block_to_file_chunk
from app.ui.utils.tool_output import (
    documents_from_tool_content,
    references_from_tool_content,
    tool_message_content,
    tool_message_failed,
)

Chunk = dict[str, Any]

TOOL_CALL_BLOCKS = {"tool_call", "tool_call_chunk"}
SERVER_TOOL_CALL_BLOCKS = {"server_tool_call", "server_tool_call_chunk"}
MEDIA_BLOCKS = {"image", "video", "audio", "file"}
FINISH_REASONS = {
    "stop": "stop",
    "length": "length",
    "tool_call": "tool-calls",
    "tool_calls": "tool-calls",
    "content_filter": "content-filter",
    "refusal": "content-filter",
    "error": "error",
}


class UIMessageStreamMapper:
    """Stateful translator: `map(event)` returns the chunks for one LangChain event."""

    def __init__(self, message_id: str) -> None:
        self.message_id = message_id
        self.started = False
        self.step_open = False
        self.model_name: str | None = None
        self.usage: dict[str, int] = {}
        self.finish_reason: str | None = None
        self.tool_names: dict[str, str] = {}
        self.tool_inputs_ready: set[str] = set()
        self.tool_call_id_by_block_index: dict[int, str] = {}
        self.tool_output_buffers: dict[str, str] = {}
        self.streamed_media_by_block_index: dict[int, bytearray] = {}
        self.source_urls_seen: set[str] = set()
        self.document_ids_seen: set[str] = set()
        self.todos: Any = None

    def map(self, event: dict[str, Any]) -> list[Chunk]:
        """Return the UI chunks for one event (possibly none)."""
        method = event.get("method")
        params = event.get("params", {})
        is_subagent_event = bool(params.get("namespace"))
        event_data = params.get("data")

        if method == "messages":
            return (
                [] if is_subagent_event else self._messages(event_payload(event_data))
            )
        if method == "tools":
            return self._tools(event_payload(event_data))
        if method == "values":
            return self._values(event_data)
        if method == "custom":
            return self._custom(event_data)
        return []

    def finish(self) -> list[Chunk]:
        """Close the open step and the message."""
        chunks = self._close_step() if self.step_open else []
        if self.started:
            chunks.append(
                {"type": "finish", "finishReason": self.finish_reason or "stop"}
            )
        return chunks

    def _messages(self, payload: dict[str, Any]) -> list[Chunk]:
        event_name = payload.get("event")
        if event_name == "message-start":
            return self._message_start(payload)
        if event_name == "content-block-start":
            return self._block_start(payload["index"], payload["content"])
        if event_name == "content-block-delta":
            return self._block_delta(payload["index"], payload["delta"])
        if event_name == "content-block-finish":
            return self._block_finish(payload["index"], payload["content"])
        if event_name == "message-finish":
            return self._message_finish(payload)
        if event_name == "error":
            return [
                {"type": "error", "errorText": payload.get("message", "Unknown error")}
            ]
        return []

    def _message_start(self, payload: dict[str, Any]) -> list[Chunk]:
        if payload.get("role") != "ai":
            return []
        chunks: list[Chunk] = []
        if not self.started:
            self.started = True
            chunks.append({"type": "start", "messageId": self.message_id})
        if self.step_open:
            chunks += self._close_step()
        self.step_open = True
        chunks.append({"type": "start-step"})
        metadata = payload.get("metadata") or {}
        self.model_name = metadata.get("model") or self.model_name
        return chunks

    def _message_finish(self, payload: dict[str, Any]) -> list[Chunk]:
        if not self.step_open:
            return []
        metadata = payload.get("metadata") or {}
        self.model_name = metadata.get("model_name") or self.model_name
        raw_reason = payload.get("normalized_finish_reason") or payload.get(
            "finish_reason"
        )
        if raw_reason:
            self.finish_reason = FINISH_REASONS.get(raw_reason, "other")
        for counter_name, count in (payload.get("usage") or {}).items():
            if isinstance(count, int):
                self.usage[counter_name] = self.usage.get(counter_name, 0) + count
        chunks = self._close_step()
        message_metadata = {"usage": self.usage, "model": self.model_name}
        chunks.append({"type": "message-metadata", "messageMetadata": message_metadata})
        return chunks

    def _close_step(self) -> list[Chunk]:
        self.step_open = False
        return [{"type": "finish-step"}]

    def _block_start(self, index: int, block: dict[str, Any]) -> list[Chunk]:
        block_type = block.get("type")
        if block_type == "text":
            return [{"type": "text-start", "id": str(index)}]
        if block_type == "reasoning":
            return [{"type": "reasoning-start", "id": str(index)}]
        is_tool_call = block_type in TOOL_CALL_BLOCKS | SERVER_TOOL_CALL_BLOCKS
        if is_tool_call and block.get("id"):
            self.tool_call_id_by_block_index[index] = block["id"]
            is_server_tool = block_type in SERVER_TOOL_CALL_BLOCKS
            return self._tool_input_start(
                block["id"], block.get("name"), is_server_tool
            )
        return []

    def _block_delta(self, index: int, delta: dict[str, Any]) -> list[Chunk]:
        delta_type = delta.get("type")
        if delta_type == "text-delta":
            return [{"type": "text-delta", "id": str(index), "delta": delta["text"]}]
        if delta_type == "reasoning-delta":
            return [
                {
                    "type": "reasoning-delta",
                    "id": str(index),
                    "delta": delta["reasoning"],
                }
            ]
        if delta_type == "tool-call-delta" and delta.get("args"):
            tool_call_id = self.tool_call_id_by_block_index.get(index)
            if tool_call_id:
                return [
                    {
                        "type": "tool-input-delta",
                        "toolCallId": tool_call_id,
                        "inputTextDelta": delta["args"],
                    }
                ]
        if delta_type == "data-delta":
            self.streamed_media_by_block_index.setdefault(index, bytearray()).extend(
                base64.b64decode(delta["data"])
            )
        return []

    def _block_finish(self, index: int, block: dict[str, Any]) -> list[Chunk]:
        block_type = block.get("type")
        if block_type == "text":
            return [
                self._text_end(index, block),
                *self._citation_sources(block),
            ]
        if block_type == "reasoning":
            return [{"type": "reasoning-end", "id": str(index)}]
        if block_type in {"tool_call", "server_tool_call"} and block.get("id"):
            is_server_tool = block_type == "server_tool_call"
            chunks = self._tool_input_start(
                block["id"], block.get("name"), is_server_tool
            )
            return chunks + self._tool_input_available(
                block["id"], block.get("args"), is_server_tool
            )
        if block_type == "invalid_tool_call" and block.get("id"):
            return self._invalid_tool_call(block)
        if block_type == "server_tool_result":
            is_failure = block.get("status") == "error"
            return self._tool_output(
                block["tool_call_id"], block.get("output"), is_failure, True
            )
        if block_type in MEDIA_BLOCKS:
            return self._media(index, block)
        if block_type == "non_standard":
            return [{"type": "data-non-standard", "data": block.get("value", {})}]
        return []

    def _invalid_tool_call(self, block: dict[str, Any]) -> list[Chunk]:
        chunks = self._tool_input_start(block["id"], block.get("name"), False)
        chunks.append(
            {
                "type": "tool-input-error",
                "toolCallId": block["id"],
                "toolName": block.get("name") or "unknown",
                "input": block.get("args"),
                "errorText": block.get("error") or "Invalid tool call",
            }
        )
        self.tool_inputs_ready.add(block["id"])
        return chunks

    def _media(self, index: int, block: dict[str, Any]) -> list[Chunk]:
        streamed_bytes = self.streamed_media_by_block_index.pop(index, None)
        has_inline_data = block.get("url") or block.get("base64")
        if streamed_bytes and not has_inline_data:
            block = {
                **block,
                "base64": base64.b64encode(bytes(streamed_bytes)).decode(),
            }
        file_chunk = media_block_to_file_chunk(block)
        return [file_chunk] if file_chunk else []

    def _text_end(self, index: int, text_block: dict[str, Any]) -> Chunk:
        """Close a text part, noting the numbers of the search results it cites."""
        chunk: Chunk = {"type": "text-end", "id": str(index)}
        reference_ids = cited_reference_ids(text_block)
        if reference_ids:
            chunk["providerMetadata"] = {"mistral": {"referenceIds": reference_ids}}
        return chunk

    def _citation_sources(self, text_block: dict[str, Any]) -> list[Chunk]:
        citations = [
            annotation
            for annotation in text_block.get("annotations", [])
            if annotation.get("type") == "citation" and annotation.get("url")
        ]
        return [
            self._source(citation["url"], citation.get("title"))
            for citation in citations
            if citation["url"] not in self.source_urls_seen
        ]

    def _tool_input_start(
        self, tool_call_id: str, tool_name: str | None, is_server_tool: bool
    ) -> list[Chunk]:
        if tool_call_id in self.tool_names:
            return []
        self.tool_names[tool_call_id] = tool_name or "unknown"
        chunk: Chunk = {
            "type": "tool-input-start",
            "toolCallId": tool_call_id,
            "toolName": self.tool_names[tool_call_id],
        }
        if is_server_tool:
            chunk["providerExecuted"] = True
        return [chunk]

    def _tool_input_available(
        self, tool_call_id: str, arguments: Any, is_server_tool: bool
    ) -> list[Chunk]:
        if tool_call_id in self.tool_inputs_ready:
            return []
        self.tool_inputs_ready.add(tool_call_id)
        chunk: Chunk = {
            "type": "tool-input-available",
            "toolCallId": tool_call_id,
            "toolName": self.tool_names[tool_call_id],
            "input": arguments if arguments is not None else {},
        }
        if is_server_tool:
            chunk["providerExecuted"] = True
        return [chunk]

    def _tools(self, payload: dict[str, Any]) -> list[Chunk]:
        event_name = payload.get("event")
        tool_call_id = payload.get("tool_call_id")
        if not tool_call_id:
            return []
        if event_name == "tool-started":
            chunks = self._tool_input_start(
                tool_call_id, payload.get("tool_name"), False
            )
            return chunks + self._tool_input_available(
                tool_call_id, payload.get("input"), False
            )
        if event_name == "tool-output-delta":
            return self._tool_output_progress(tool_call_id, payload.get("delta", ""))
        if event_name == "tool-finished":
            tool_output = payload.get("output")
            content = tool_message_content(tool_output)
            return self._tool_output(
                tool_call_id, content, tool_message_failed(tool_output), False
            )
        if event_name == "tool-error":
            error_text = payload.get("message", "Tool failed")
            return [
                {
                    "type": "tool-output-error",
                    "toolCallId": tool_call_id,
                    "errorText": error_text,
                }
            ]
        return []

    def _tool_output_progress(self, tool_call_id: str, delta: str) -> list[Chunk]:
        output_so_far = self.tool_output_buffers.get(tool_call_id, "") + delta
        self.tool_output_buffers[tool_call_id] = output_so_far
        return [
            {
                "type": "tool-output-available",
                "toolCallId": tool_call_id,
                "output": output_so_far,
                "preliminary": True,
            }
        ]

    def _tool_output(
        self, tool_call_id: str, output: Any, is_failure: bool, is_server_tool: bool
    ) -> list[Chunk]:
        self.tool_output_buffers.pop(tool_call_id, None)
        provider_flag = {"providerExecuted": True} if is_server_tool else {}
        if is_failure:
            error_text = output if isinstance(output, str) else str(output)
            return [
                {
                    "type": "tool-output-error",
                    "toolCallId": tool_call_id,
                    "errorText": error_text,
                    **provider_flag,
                }
            ]
        chunks: list[Chunk] = [
            {
                "type": "tool-output-available",
                "toolCallId": tool_call_id,
                "output": output,
                **provider_flag,
            }
        ]
        for reference in references_from_tool_content(output).values():
            if reference["url"] not in self.source_urls_seen:
                chunks.append(self._source(reference["url"], reference["title"]))
        for attachment_id, file_name in documents_from_tool_content(output).items():
            if attachment_id not in self.document_ids_seen:
                chunks.append(self._document_source(attachment_id, file_name))
        return chunks

    def _document_source(self, attachment_id: str, file_name: str) -> Chunk:
        self.document_ids_seen.add(attachment_id)
        return {
            "type": "source-document",
            "sourceId": attachment_id,
            "mediaType": "application/pdf",
            "title": file_name,
        }

    def _source(self, url: str, title: str | None) -> Chunk:
        self.source_urls_seen.add(url)
        return {
            "type": "source-url",
            "sourceId": url,
            "url": url,
            "title": title or url,
        }

    def _values(self, state_values: Any) -> list[Chunk]:
        """Deep agents keep their plan in `todos`; expose it as one updatable data part."""
        todos = state_values.get("todos") if isinstance(state_values, dict) else None
        if todos is None or todos == self.todos:
            return []
        self.todos = todos
        return [{"type": "data-todos", "id": "todos", "data": todos}]

    def _custom(self, custom_data: Any) -> list[Chunk]:
        if not isinstance(custom_data, dict):
            return [{"type": "data-custom", "data": custom_data, "transient": True}]
        event_name = custom_data.get("name") or "custom"
        return [
            {
                "type": f"data-{event_name}",
                "data": custom_data.get("payload"),
                "transient": True,
            }
        ]
