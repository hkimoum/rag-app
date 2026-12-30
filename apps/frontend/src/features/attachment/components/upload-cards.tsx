import { useMutationState } from '@tanstack/react-query'
import { uploadAttachmentMutationOptions } from '#/features/attachment/api/mutations'
import AttachmentCard from '#/features/attachment/components/attachment-card'
import {
  FailureLabel,
  ProgressLabel,
} from '#/features/attachment/components/status-label'

/** Uploads still running or failed; finished ones appear as stored documents. */
export function useUnfinishedUploads() {
  return useMutationState({
    filters: {
      mutationKey: uploadAttachmentMutationOptions.mutationKey,
      predicate: ({ state }) => state.status !== 'success',
    },
    select: ({ mutationId, state }) => ({
      id: mutationId,
      fileName: (state.variables as File).name,
      hasFailed: state.status === 'error',
    }),
  })
}

export default function UploadCards() {
  const uploads = useUnfinishedUploads()

  return [...uploads].reverse().map((upload) => (
    <AttachmentCard key={upload.id} fileName={upload.fileName}>
      {upload.hasFailed ? (
        <FailureLabel text="Upload failed" />
      ) : (
        <ProgressLabel text="Uploading file…" />
      )}
    </AttachmentCard>
  ))
}
