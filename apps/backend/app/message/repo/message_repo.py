from typing import Annotated
from uuid import UUID

from fastapi import Depends
from sqlmodel import Session, col, select

from app.message.model.message import Message
from app.message.schema.feedback import Feedback
from app.message.schema.message_create import MessageCreate
from core.database import SessionDep
from utils.utc_datetime import get_datetime_utc


class MessageRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_messages(self, conversation_id: UUID) -> list[Message]:
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(col(Message.created_at), col(Message.id))
        )
        return list(self.session.exec(statement).all())

    def get_message(self, conversation_id: UUID, message_id: UUID) -> Message | None:
        statement = select(Message).where(
            Message.id == message_id, Message.conversation_id == conversation_id
        )
        return self.session.exec(statement).first()

    def create_message(
        self, message_in: MessageCreate, message_id: UUID | None = None
    ) -> Message:
        now = get_datetime_utc()
        update: dict[str, object] = {"created_at": now, "updated_at": now}
        if message_id is not None:
            update["id"] = message_id
        db_message = Message.model_validate(message_in, update=update)
        self.session.add(db_message)
        self.session.commit()
        self.session.refresh(db_message)
        return db_message

    def update_feedback(self, db_message: Message, feedback: Feedback) -> Message:
        db_message.sqlmodel_update(
            {"feedback": feedback, "updated_at": get_datetime_utc()}
        )
        self.session.add(db_message)
        self.session.commit()
        self.session.refresh(db_message)
        return db_message


def get_message_repository(session: SessionDep) -> MessageRepository:
    return MessageRepository(session)


MessageRepositoryDep = Annotated[MessageRepository, Depends(get_message_repository)]
