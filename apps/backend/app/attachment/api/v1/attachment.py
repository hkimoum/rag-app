from typing import Annotated
from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, File, Query, UploadFile
from fastapi.responses import StreamingResponse

from app.attachment.schema.attachment_read import AttachmentRead
from app.attachment.service.attachment_service_dep import AttachmentServiceDep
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
    # Always a generic binary download, so an uploaded HTML file never runs in the browser.
    return StreamingResponse(
        download.content,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": (
                f"attachment; filename*=utf-8''{quote(download.title, safe='')}"
            ),
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post("/")
def create_attachment(
    service: AttachmentServiceDep,
    background_tasks: BackgroundTasks,
    file: Annotated[UploadFile, File()],
) -> ApiResponse[AttachmentRead]:
    attachment = service.create_attachment(file)
    # ponytail: runs in this process; use a job queue if many files are embedded at once.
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
