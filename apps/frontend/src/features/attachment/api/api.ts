import type { ApiResponse } from '#/types/api-response.type'
import type { PaginatedResponse } from '#/types/paginated-response.type'
import type {
  Attachment,
  AttachmentResponse,
} from '#/features/attachment/attachment.type'

const ATTACHMENT_API = import.meta.env.VITE_V1_API_URL + '/attachments/'

export async function getAttachments(
  page: number,
): Promise<PaginatedResponse<Attachment>> {
  const response = await fetch(`${ATTACHMENT_API}?page=${page}&size=50`)
  if (!response.ok) throw new Error('Failed to fetch documents')

  const body: ApiResponse<PaginatedResponse<AttachmentResponse>> =
    await response.json()

  return {
    ...body.data,
    items: body.data.items.map(({ created_at, updated_at, ...attachment }) => ({
      ...attachment,
      createdAt: created_at,
      updatedAt: updated_at,
    })),
  }
}

export function getAttachmentDownloadUrl(attachmentId: string): string {
  return `${ATTACHMENT_API}${attachmentId}/download`
}

export async function uploadAttachment(file: File): Promise<Attachment> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(ATTACHMENT_API, {
    method: 'POST',
    body: formData,
  })
  if (!response.ok) throw new Error('Failed to upload file')

  const body: ApiResponse<AttachmentResponse> = await response.json()

  const { created_at, updated_at, ...attachment } = body.data

  return {
    ...attachment,
    createdAt: created_at,
    updatedAt: updated_at,
  }
}

export async function retryAttachment(attachmentId: string): Promise<void> {
  const response = await fetch(`${ATTACHMENT_API}${attachmentId}/retry`, {
    method: 'POST',
  })
  if (!response.ok) throw new Error('Failed to retry embedding')
}

export async function deleteAttachment(attachmentId: string): Promise<void> {
  const response = await fetch(`${ATTACHMENT_API}${attachmentId}`, {
    method: 'DELETE',
  })
  if (!response.ok) throw new Error('Failed to delete file')
}
