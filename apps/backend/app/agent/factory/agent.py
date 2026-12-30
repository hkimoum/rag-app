from typing import Annotated

from fastapi import Depends
from langchain.agents import create_agent
from langchain_mistralai import ChatMistralAI
from langgraph.graph.state import CompiledStateGraph

from app.agent.core.checkpoint import CheckpointerDep
from app.agent.middlewares.current_date import CurrentDateMiddleware
from app.agent.providers.mistral.middleware import MistralReferenceMiddleware
from app.agent.tools.lookup_database import make_lookup_database
from app.features.retrieval.service.retrieval_service_dep import RetrievalServiceDep
from core.config import settings

research_instructions = """You are a helpful assistant. Help the user with their request. Be short and direct, no sugar-coating.

## Citations

Search results come with numbered references. Cite the reference that supports each statement you take from them.
"""

model = ChatMistralAI(
    api_key=settings.MISTRAL_API_KEY, model_name="mistral-medium-latest"
)


def get_agent(checkpointer: CheckpointerDep, retrieval_service: RetrievalServiceDep):
    return create_agent(
        model=model,
        tools=[make_lookup_database(retrieval_service)],
        system_prompt=research_instructions,
        middleware=[CurrentDateMiddleware(), MistralReferenceMiddleware()],
        checkpointer=checkpointer,
    )


AgentDep = Annotated[CompiledStateGraph, Depends(get_agent)]
