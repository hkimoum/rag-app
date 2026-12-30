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

/** The embedding state of a stored document, or its date once searchable. */
export default function AttachmentStatus({
  attachment,
}: AttachmentStatusProps) {
  const queryClient = useQueryClient()
  const { mutate, isPending } = useMutation({
    ...retryAttachmentMutationOptions,
    // Also after an error: another tab may have retried or deleted the document.
    onSettled: () =>
      queryClient.invalidateQueries({
        queryKey: attachmentsQueryOptions.queryKey,
      }),
  })

  if (attachment.status === 'embedding' || isPending) {
    return <ProgressLabel text="Uploaded, embedding…" />
  }

  if (attachment.status === 'failed') {
    return (
      <div className="flex flex-wrap items-center gap-x-2">
        <FailureLabel text="Embedding failed" />
        {/* `relative` keeps the button above the clickable layer of the card. */}
        <Button
          variant="link"
          size="xs"
          className="relative px-0 underline"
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
