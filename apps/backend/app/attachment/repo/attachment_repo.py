import uuid
from collections.abc import Iterable
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, col, func, select, update

from app.attachment.model.attachment import Attachment
from app.attachment.schema.attachment_create import AttachmentCreate
from app.attachment.schema.attachment_status import AttachmentStatus
from core.database import SessionDep
from utils.utc_datetime import get_datetime_utc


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

    def get_by_storage_keys(self, storage_keys: Iterable[str]) -> list[Attachment]:
        statement = select(Attachment).where(
            col(Attachment.storage_key).in_(storage_keys)
        )
        return list(self.session.exec(statement).all())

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

    def update_status(self, attachment_id: uuid.UUID, status: AttachmentStatus) -> None:
        self.session.exec(
            update(Attachment)
            .where(col(Attachment.id) == attachment_id)
            .values(status=status, updated_at=get_datetime_utc())
        )
        self.session.commit()

    def claim_failed_attachment(self, attachment_id: uuid.UUID) -> bool:
        """Move a failed attachment back to embedding; only one of two retries wins."""
        claimed = self.session.exec(
            update(Attachment)
            .where(
                col(Attachment.id) == attachment_id,
                col(Attachment.status) == AttachmentStatus.FAILED,
            )
            .values(status=AttachmentStatus.EMBEDDING, updated_at=get_datetime_utc())
        )
        self.session.commit()
        return claimed.rowcount == 1

    def fail_interrupted_embeddings(self) -> None:
        self.session.exec(
            update(Attachment)
            .where(col(Attachment.status) == AttachmentStatus.EMBEDDING)
            .values(status=AttachmentStatus.FAILED, updated_at=get_datetime_utc())
        )
        self.session.commit()

    def release_connection(self) -> None:
        """End the read transaction, so slow work does not hold a pooled connection."""
        self.session.commit()

    def delete_attachment(self, attachment: Attachment) -> None:
        self.session.delete(attachment)
        self.session.commit()


def get_attachment_repository(session: SessionDep) -> AttachmentRepository:
    return AttachmentRepository(session)


AttachmentRepositoryDep = Annotated[
    AttachmentRepository, Depends(get_attachment_repository)
]
