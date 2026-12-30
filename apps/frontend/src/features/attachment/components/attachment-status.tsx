import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Button } from '#/components/ui/button'
import { retryAttachmentMutationOptions } from '#/features/attachment/api/mutations'
import { attachmentsQueryOptions } from '#/features/attachment/api/queries'
import type { Attachment } from '#/features/attachment/attachment.type'
import {
  FailureLabel,
  ProgressLabel,
} from '#/features/attachment/components/status-label'

interface AttachmentStatusProps {
  attachment: Attachment
}

export default function AttachmentStatus({
  attachment,
}: AttachmentStatusProps) {
  const queryClient = useQueryClient()
  const refreshAttachments = () =>
    queryClient.invalidateQueries({
      queryKey: attachmentsQueryOptions.queryKey,
    })
  const { mutate, isPending } = useMutation({
    ...retryAttachmentMutationOptions,
    onSettled: refreshAttachments,
  })

  if (attachment.status === 'embedding' || isPending) {
    return <ProgressLabel text="Uploaded, embedding…" />
  }

  if (attachment.status === 'failed') {
    return (
      <div className="flex flex-wrap items-center gap-x-2">
        <FailureLabel text="Embedding failed" />
        <Button
          variant="link"
          size="xs"
          className="px-0 underline"
          aria-label={`Retry embedding ${attachment.title}`}
          onClick={() => mutate(attachment.id)}
        >
          Retry
        </Button>
      </div>
    )
  }

  return (
    <time dateTime={attachment.createdAt}>
      {new Date(attachment.createdAt).toLocaleDateString(undefined, {
        dateStyle: 'medium',
      })}
    </time>
  )
}
