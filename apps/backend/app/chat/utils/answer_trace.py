import asyncio
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from langchain_core.runnables import RunnableConfig
from langfuse import LangfuseAgent, propagate_attributes
from langfuse.langchain import CallbackHandler

from core.tracing import langfuse

TRACE_NAME = "answer-question"


@contextmanager
def answer_trace(
    conversation_id: UUID, message_id: UUID, question: str
) -> Iterator[LangfuseAgent]:
    with propagate_attributes(session_id=str(conversation_id), trace_name=TRACE_NAME):
        trace = langfuse.start_observation(
            trace_context={"trace_id": langfuse.create_trace_id(seed=str(message_id))},
            name=TRACE_NAME,
            as_type="agent",
            input=question,
        )
        try:
            yield trace
        except asyncio.CancelledError, GeneratorExit:
            trace.update(level="WARNING", status_message="Stopped by the user")
            raise
        finally:
            trace.end()


def traced_agent_config(conversation_id: UUID, trace: LangfuseAgent) -> RunnableConfig:
    langchain_tracer = CallbackHandler(
        trace_context={"trace_id": trace.trace_id, "parent_span_id": trace.id}
    )
    return {
        "configurable": {"thread_id": str(conversation_id)},
        "callbacks": [langchain_tracer],
        "run_name": "run-graph",
    }
