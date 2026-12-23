from typing import Annotated

from fastapi import Depends
from langchain.agents import create_agent
from langchain_mistralai import ChatMistralAI
from langgraph.graph.state import CompiledStateGraph

from app.agent.core.checkpoint import CheckpointerDep
from app.agent.middlewares.current_date import CurrentDateMiddleware
from app.agent.providers.mistral.middleware import MistralReferenceMiddleware
from app.agent.tools.internet_search import internet_search
from core.config import settings

research_instructions = """You are an expert researcher. Your job is to conduct thorough research and then write a polished report.

You have access to an internet search tool as your primary means of gathering information.

## `internet_search`

Use this to run an internet search for a given query. You can specify the max number of results to return, the topic, and whether raw content should be included.
"""

model = ChatMistralAI(
    api_key=settings.MISTRAL_API_KEY, model_name="mistral-small-latest"
)


def get_agent(checkpointer: CheckpointerDep):
    return create_agent(
        model=model,
        tools=[internet_search],
        system_prompt=research_instructions,
        middleware=[CurrentDateMiddleware(), MistralReferenceMiddleware()],
        checkpointer=checkpointer,
    )


AgentDep = Annotated[CompiledStateGraph, Depends(get_agent)]

# ConversationRepositoryDep = Annotated[
#     ConversationRepository, Depends(get_conversation_repository)
# ]
