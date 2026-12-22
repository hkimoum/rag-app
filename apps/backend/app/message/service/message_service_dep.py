from typing import Annotated

from fastapi import Depends

from app.message.repo.message_repo import MessageRepositoryDep
from app.message.service.message_service import MessageService
from app.message.service.message_service_base import MessageServiceBase


def get_message_service(
    repository: MessageRepositoryDep,
) -> MessageServiceBase:
    return MessageService(repository)


MessageServiceDep = Annotated[
    MessageServiceBase, Depends(get_message_service)
]
