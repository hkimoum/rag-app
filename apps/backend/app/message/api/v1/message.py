from uuid import UUID

from fastapi import APIRouter

from app.message.schema.message_read import MessageRead
from app.message.service.message_service_dep import MessageServiceDep
from common.schema.api_response import ApiResponse

router = APIRouter(
    prefix="/conversations/{conversation_id}/messages", tags=["messages"]
)


@router.get("/")
def get_messages(
    conversation_id: UUID, service: MessageServiceDep
) -> ApiResponse[list[MessageRead]]:
    messages = service.get_messages(conversation_id)
    fetched = len(messages)
    noun = "message was" if fetched == 1 else "messages were"
    return ApiResponse(
        message=f"{fetched} {noun} fetched successfully", data=messages
    )
