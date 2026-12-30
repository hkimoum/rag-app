from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, File, Query, UploadFile
from fastapi.responses import StreamingResponse

from app.attachment.schema.attachment_read import AttachmentRead
from app.attachment.service.attachment_service_dep import AttachmentServiceDep
from app.attachment.utils.download_headers import never_rendered_download_headers
from common.schema.api_response import ApiResponse
from common.schema.paginated_response import PaginatedResponse

router = APIRouter(prefix="/attachments", tags=["attachments"])


@router.get("/")
def get_attachments(
    service: AttachmentServiceDep,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> ApiResponse[PaginatedResponse[AttachmentRead]]:
    attachments = service.get_attachments(page=page, size=size)
    return ApiResponse(message="Attachments fetched successfully", data=attachments)


@router.get("/{attachment_id}/download", response_class=StreamingResponse)
def download_attachment(
    attachment_id: UUID, service: AttachmentServiceDep
) -> StreamingResponse:
    download = service.download_attachment(attachment_id)
    return StreamingResponse(
        download.content, headers=never_rendered_download_headers(download.title)
    )


@router.post("/")
def create_attachment(
    service: AttachmentServiceDep,
    background_tasks: BackgroundTasks,
    file: Annotated[UploadFile, File()],
) -> ApiResponse[AttachmentRead]:
    attachment = service.create_attachment(file)
    background_tasks.add_task(service.embed_attachment, attachment.id)
    return ApiResponse(message="Attachment created successfully", data=attachment)


@router.post("/{attachment_id}/retry")
def retry_attachment(
    attachment_id: UUID,
    service: AttachmentServiceDep,
    background_tasks: BackgroundTasks,
) -> ApiResponse[AttachmentRead]:
    attachment = service.prepare_retry(attachment_id)
    background_tasks.add_task(service.embed_attachment, attachment_id)
    return ApiResponse(message="Attachment embedding restarted", data=attachment)


@router.delete("/{attachment_id}")
def delete_attachment(
    attachment_id: UUID, service: AttachmentServiceDep
) -> ApiResponse[None]:
    service.delete_attachment(attachment_id)
    return ApiResponse(message="Attachment deleted successfully", data=None)
