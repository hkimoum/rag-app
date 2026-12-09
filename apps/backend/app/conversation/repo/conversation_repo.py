from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, col, delete, select

from apps.backend.app.conversation.model.conversation import Conversation
from apps.backend.core.database import SessionDep


class ConversationRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_conversations(self) -> list[Conversation]:
        statement = select(Conversation).order_by(col(Conversation.created_at).desc())
        return list(self.session.exec(statement).all())

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        statement = select(Conversation).where(Conversation.id == conversation_id)
        return self.session.exec(statement).first()

    def create_conversation(self, conversation: Conversation) -> Conversation:
        self.session.add(conversation)
        self.session.flush()
        self.session.refresh(conversation)
        return conversation

    def update_conversation(self, conversation_id: str, updated_conversation: Conversation) -> Conversation:
        existing_conversation = self.get_conversation(conversation_id)

        if existing_conversation is None:
            return None

        for key, value in updated_conversation.model_dump(exclude_unset=True).items():
            setattr(existing_conversation, key, value)

        self.session.flush()
        self.session.refresh(existing_conversation)
        return existing_conversation

    def delete_conversation(self, conversation_id: str) -> bool:
        statement = delete(Conversation).where(Conversation.id == conversation_id)
        result = self.session.exec(statement)
        return result.rowcount > 0


def get_conversation_repository(session: SessionDep) -> ConversationRepository:
    return ConversationRepository(session)


ConversationRepositoryDep = Annotated[ConversationRepository, Depends(get_conversation_repository)]
