from abc import ABC, abstractmethod
from typing import Annotated

from fastapi import Depends

from apps.backend.app.conversation.repo.conversation_repo import (
    ConversationRepositoryDep,
)
from apps.backend.app.conversation.schema.conversation_create import ConversationCreate
from apps.backend.app.conversation.schema.conversation_read import ConversationRead
from apps.backend.app.conversation.service.conversation_service import (
    ConversationService,
)


class ConversationServiceBase(ABC):
    @abstractmethod
    def get_conversations(self) -> list[ConversationRead]:
        pass

    @abstractmethod
    def get_conversation(self, conversation_id: str) -> ConversationRead:
        pass

    @abstractmethod
    def create_conversation(self, conversation: ConversationCreate) -> ConversationRead:
        pass

    @abstractmethod
    def update_conversation(
        self, conversation_id: str, updated_conversation: ConversationCreate
    ) -> ConversationRead:
        pass

    @abstractmethod
    def delete_conversation(self, conversation_id: str) -> bool:
        pass


def get_conversation_service(
    repository: ConversationRepositoryDep,
) -> ConversationServiceBase:
    return ConversationService(repository)


ConversationServiceDep = Annotated[
    ConversationServiceBase, Depends(get_conversation_service)
]
