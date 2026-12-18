import uuid
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, col, func, select

from app.conversation.model.conversation import Conversation
from app.conversation.schema.conversation_create import ConversationCreate
from app.conversation.schema.conversation_update import ConversationUpdate
from core.database import SessionDep
from utils.utc_datetime import get_datetime_utc


class ConversationRepository:
    def __init__(self, session: Session):
        self.session = session

    def count_conversations(self) -> int:
        statement = select(func.count()).select_from(Conversation)
        return self.session.exec(statement).one()

    def get_conversations(self, offset: int, limit: int) -> list[Conversation]:
        statement = (
            select(Conversation)
            .order_by(col(Conversation.created_at).desc(), col(Conversation.id))
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def get_conversation(self, conversation_id: uuid.UUID) -> Conversation | None:
        return self.session.get(Conversation, conversation_id)

    def create_conversation(self, conversation_in: ConversationCreate) -> Conversation:
        now = get_datetime_utc()
        db_conversation = Conversation.model_validate(
            conversation_in, update={"created_at": now, "updated_at": now}
        )
        self.session.add(db_conversation)
        self.session.commit()
        self.session.refresh(db_conversation)
        return db_conversation

    def update_conversation(
        self, db_conversation: Conversation, conversation_in: ConversationUpdate
    ) -> Conversation:
        conversation_data = conversation_in.model_dump(exclude_unset=True)
        db_conversation.sqlmodel_update(
            conversation_data, update={"updated_at": get_datetime_utc()}
        )
        self.session.add(db_conversation)
        self.session.commit()
        self.session.refresh(db_conversation)
        return db_conversation

    def delete_conversation(self, db_conversation: Conversation) -> None:
        self.session.delete(db_conversation)
        self.session.commit()


def get_conversation_repository(session: SessionDep) -> ConversationRepository:
    return ConversationRepository(session)


ConversationRepositoryDep = Annotated[
    ConversationRepository, Depends(get_conversation_repository)
]
