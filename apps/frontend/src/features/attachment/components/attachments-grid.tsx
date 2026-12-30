import { useInfiniteQuery } from '@tanstack/react-query'
import { DownloadIcon } from 'lucide-react'
import { Button, buttonVariants } from '#/components/ui/button'
import { Skeleton } from '#/components/ui/skeleton'
import { getAttachmentDownloadUrl } from '#/features/attachment/api/api'
import { attachmentsQueryOptions } from '#/features/attachment/api/queries'
import AttachmentCard from '#/features/attachment/components/attachment-card'
import AttachmentStatus from '#/features/attachment/components/attachment-status'
import DeleteAttachmentButton from '#/features/attachment/components/delete-attachment-button'
import EmptyAttachments from '#/features/attachment/components/empty-attachments'
import UploadCards, {
  useUnfinishedUploads,
} from '#/features/attachment/components/upload-cards'

interface AttachmentsGridProps {
  onFilesSelected: (files: FileList) => void
}

export default function AttachmentsGrid({
  onFilesSelected,
}: AttachmentsGridProps) {
  const {
    data,
    isPending,
    isError,
    refetch,
    hasNextPage,
    fetchNextPage,
    isFetchingNextPage,
  } = useInfiniteQuery(attachmentsQueryOptions)

  const uploads = useUnfinishedUploads()

  const attachments = data?.pages.flatMap((page) => page.items) ?? []
  // Uploads show as cards, so the first upload must switch to the grid.
  const isEmpty =
    !isPending && !isError && attachments.length === 0 && uploads.length === 0

  if (isEmpty) return <EmptyAttachments onFilesSelected={onFilesSelected} />

  return (
    <>
      {isError && (
        <div
          role="alert"
          className="flex items-center justify-between rounded-xl border p-3 text-sm text-destructive"
        >
          Failed to load documents
          <Button variant="outline" size="sm" onClick={() => void refetch()}>
            Retry
          </Button>
        </div>
      )}
      <ul
        aria-label="Documents"
        aria-busy={isPending}
        className="grid grid-cols-2 gap-x-5 gap-y-7 sm:grid-cols-[repeat(auto-fill,minmax(9rem,1fr))]"
      >
        <UploadCards />
        {attachments.map((attachment) => {
          const downloadUrl = getAttachmentDownloadUrl(attachment.id)

          return (
            <AttachmentCard
              key={attachment.id}
              fileName={attachment.title}
              downloadUrl={downloadUrl}
              isSearchable={attachment.status === 'embedded'}
              actions={
                <>
                  <a
                    href={downloadUrl}
                    aria-label={`Download ${attachment.title}`}
                    className={buttonVariants({
                      variant: 'ghost',
                      size: 'icon-sm',
                    })}
                  >
                    <DownloadIcon aria-hidden="true" />
                  </a>
                  {/* The server refuses to delete a document it is embedding. */}
                  {attachment.status !== 'embedding' && (
                    <DeleteAttachmentButton attachment={attachment} />
                  )}
                </>
              }
            >
              <AttachmentStatus attachment={attachment} />
            </AttachmentCard>
          )
        })}
        {isPending &&
          Array.from({ length: 4 }, (_, index) => (
            <li key={index} aria-hidden="true">
              <Skeleton className="h-34 rounded-xl" />
            </li>
          ))}
      </ul>
      {hasNextPage && (
        <Button
          variant="outline"
          className="self-center"
          disabled={isFetchingNextPage}
          onClick={() => void fetchNextPage()}
        >
          Load more
        </Button>
      )}
    </>
  )
}
