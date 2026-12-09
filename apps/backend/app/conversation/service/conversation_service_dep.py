from typing import Annotated

from fastapi import Depends

from app.conversation.repo.conversation_repo import ConversationRepositoryDep
from app.conversation.service.conversation_service import ConversationService
from app.conversation.service.conversation_service_base import (
    ConversationServiceBase,
)


def get_conversation_service(
    repository: ConversationRepositoryDep,
) -> ConversationServiceBase:
    return ConversationService(repository)


ConversationServiceDep = Annotated[
    ConversationServiceBase, Depends(get_conversation_service)
]
