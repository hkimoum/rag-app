import { mutationOptions } from '@tanstack/react-query'
import {
  deleteAttachment,
  uploadAttachment,
} from '#/features/attachment/api/api'

export const uploadAttachmentMutationOptions = mutationOptions({
  mutationKey: ['attachments', 'upload'],
  mutationFn: uploadAttachment,
  // Failed uploads are listed from the mutation cache, so keep them for the session.
  gcTime: Infinity,
})

export const deleteAttachmentMutationOptions = mutationOptions({
  mutationFn: deleteAttachment,
})
