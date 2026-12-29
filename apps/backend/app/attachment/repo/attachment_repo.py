import uuid
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, col, func, select

from app.attachment.model.attachment import Attachment
from app.attachment.schema.attachment_create import AttachmentCreate
from core.database import SessionDep


class AttachmentRepository:
    def __init__(self, session: Session):
        self.session = session

    def count_attachments(self) -> int:
        statement = select(func.count()).select_from(Attachment)
        return self.session.exec(statement).one()

    def get_attachments(self, offset: int, limit: int) -> list[Attachment]:
        statement = (
            select(Attachment)
            .order_by(col(Attachment.created_at).desc(), col(Attachment.id))
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def get_attachment(self, attachment_id: uuid.UUID) -> Attachment | None:
        return self.session.get(Attachment, attachment_id)

    def create_attachment(
        self,
        attachment_in: AttachmentCreate,
        attachment_id: uuid.UUID,
        storage_key: str,
    ) -> Attachment:
        attachment = Attachment.model_validate(
            attachment_in,
            update={"id": attachment_id, "storage_key": storage_key},
        )
        self.session.add(attachment)
        self.session.commit()
        self.session.refresh(attachment)
        return attachment

    def delete_attachment(self, attachment: Attachment) -> None:
        self.session.delete(attachment)
        self.session.commit()


def get_attachment_repository(session: SessionDep) -> AttachmentRepository:
    return AttachmentRepository(session)


AttachmentRepositoryDep = Annotated[
    AttachmentRepository, Depends(get_attachment_repository)
]
