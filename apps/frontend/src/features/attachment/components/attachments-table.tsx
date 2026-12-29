import { useInfiniteQuery } from '@tanstack/react-query'
import { DownloadIcon } from 'lucide-react'
import { Button, buttonVariants } from '#/components/ui/button'
import { Skeleton } from '#/components/ui/skeleton'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '#/components/ui/table'
import { getAttachmentDownloadUrl } from '#/features/attachment/api/api'
import { attachmentsQueryOptions } from '#/features/attachment/api/queries'
import DeleteAttachmentButton from '#/features/attachment/components/delete-attachment-button'
import FileNameCell from '#/features/attachment/components/file-name-cell'
import UploadRows from '#/features/attachment/components/upload-rows'

export default function AttachmentsTable() {
  const {
    data,
    isPending,
    isError,
    refetch,
    hasNextPage,
    fetchNextPage,
    isFetchingNextPage,
  } = useInfiniteQuery(attachmentsQueryOptions)

  const attachments = data?.pages.flatMap((page) => page.items) ?? []
  const isEmpty = !isPending && !isError && attachments.length === 0

  return (
    <>
      <div className="overflow-hidden rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Name</TableHead>
              <TableHead>Added</TableHead>
              <TableHead>
                <span className="sr-only">Actions</span>
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            <UploadRows />
            {attachments.map((attachment) => (
              <TableRow key={attachment.id}>
                <FileNameCell fileName={attachment.title} />
                <TableCell className="text-muted-foreground">
                  <time dateTime={attachment.createdAt}>
                    {new Date(attachment.createdAt).toLocaleDateString()}
                  </time>
                </TableCell>
                <TableCell>
                  <div className="flex items-center gap-1">
                    <a
                      href={getAttachmentDownloadUrl(attachment.id)}
                      aria-label={`Download ${attachment.title}`}
                      className={buttonVariants({
                        variant: 'ghost',
                        size: 'icon-sm',
                      })}
                    >
                      <DownloadIcon aria-hidden="true" />
                    </a>
                    <DeleteAttachmentButton attachment={attachment} />
                  </div>
                </TableCell>
              </TableRow>
            ))}
            {isPending && (
              <TableRow>
                <TableCell colSpan={3}>
                  <Skeleton className="h-7 w-full" />
                </TableCell>
              </TableRow>
            )}
            {isError && (
              <TableRow>
                <TableCell colSpan={3}>
                  <div
                    role="alert"
                    className="flex items-center justify-between text-destructive"
                  >
                    Failed to load documents
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => void refetch()}
                    >
                      Retry
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            )}
            {isEmpty && (
              <TableRow>
                <TableCell
                  colSpan={3}
                  className="h-24 text-center whitespace-normal text-muted-foreground"
                >
                  No documents yet. Import a file or drop it anywhere on this
                  page.
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </div>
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
