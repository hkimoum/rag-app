from typing import Annotated

from fastapi import Depends
from langchain.agents import create_agent
from langchain_mistralai import ChatMistralAI
from langgraph.graph.state import CompiledStateGraph

from app.agent.core.checkpoint import CheckpointerDep
from app.agent.middlewares.current_date import CurrentDateMiddleware
from app.agent.providers.mistral.middleware import MistralReferenceMiddleware
from app.agent.tools.internet_search import internet_search
from app.agent.tools.lookup_database import make_lookup_database
from app.features.retrieval.service.retrieval_service_dep import RetrievalServiceDep
from core.config import settings

research_instructions = """You are an expert researcher. Your job is to conduct thorough research and then write a polished report.

You have access to a database of the user's uploaded documents and an internet search tool.

## `lookup_database`

Use this first to search the user's uploaded documents for passages relevant to a query.

## `internet_search`

Use this to run an internet search for a given query. You can specify the max number of results to return, the topic, and whether raw content should be included.

## Citations

Both tools return numbered references. Cite the reference that supports each statement you take from them, for uploaded documents as well as web pages.
"""

model = ChatMistralAI(
    api_key=settings.MISTRAL_API_KEY, model_name="mistral-medium-latest"
)


def get_agent(checkpointer: CheckpointerDep, retrieval_service: RetrievalServiceDep):
    return create_agent(
        model=model,
        tools=[make_lookup_database(retrieval_service), internet_search],
        system_prompt=research_instructions,
        middleware=[CurrentDateMiddleware(), MistralReferenceMiddleware()],
        checkpointer=checkpointer,
    )


AgentDep = Annotated[CompiledStateGraph, Depends(get_agent)]
