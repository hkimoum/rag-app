import { mutationOptions } from '@tanstack/react-query'
import {
  deleteAttachment,
  retryAttachment,
  uploadAttachment,
} from '#/features/attachment/api/api'

const KEEP_UNTIL_PAGE_CLOSES = Infinity

export const uploadAttachmentMutationOptions = mutationOptions({
  mutationKey: ['attachments', 'upload'],
  mutationFn: uploadAttachment,
  gcTime: KEEP_UNTIL_PAGE_CLOSES,
})

export const retryAttachmentMutationOptions = mutationOptions({
  mutationFn: retryAttachment,
})

export const deleteAttachmentMutationOptions = mutationOptions({
  mutationFn: deleteAttachment,
})
