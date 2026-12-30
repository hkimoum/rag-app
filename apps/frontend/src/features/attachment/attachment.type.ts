export type AttachmentStatus = 'embedding' | 'embedded' | 'failed'

export type Attachment = {
  id: string
  title: string
  status: AttachmentStatus
  createdAt: string
  updatedAt: string
}

export type AttachmentResponse = Omit<Attachment, 'createdAt' | 'updatedAt'> & {
  created_at: string
  updated_at: string
}
