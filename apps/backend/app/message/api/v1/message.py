from uuid import UUID

from fastapi import APIRouter

from app.message.schema.message_feedback_update import MessageFeedbackUpdate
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
    return ApiResponse(message=f"{fetched} {noun} fetched successfully", data=messages)


@router.patch("/{message_id}")
def update_message_feedback(
    conversation_id: UUID,
    message_id: UUID,
    feedback_in: MessageFeedbackUpdate,
    service: MessageServiceDep,
) -> ApiResponse[MessageRead]:
    message = service.update_feedback(conversation_id, message_id, feedback_in.feedback)
    return ApiResponse(message="Message feedback updated successfully", data=message)
