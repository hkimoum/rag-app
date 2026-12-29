import { useMutationState } from '@tanstack/react-query'
import { Loader2Icon, OctagonXIcon } from 'lucide-react'
import { TableCell, TableRow } from '#/components/ui/table'
import { uploadAttachmentMutationOptions } from '#/features/attachment/api/mutations'
import FileNameCell from '#/features/attachment/components/file-name-cell'

/** Uploads still running or failed; finished ones appear as stored documents. */
export default function UploadRows() {
  const uploads = useMutationState({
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

  return [...uploads].reverse().map((upload) => (
    <TableRow key={upload.id}>
      <FileNameCell fileName={upload.fileName} />
      <TableCell colSpan={2}>
        {upload.hasFailed ? (
          <span
            role="alert"
            className="flex items-center gap-1.5 text-destructive"
          >
            <OctagonXIcon className="size-4" aria-hidden="true" />
            Upload failed
          </span>
        ) : (
          <span
            role="status"
            className="flex items-center gap-1.5 text-muted-foreground"
          >
            <Loader2Icon className="size-4 animate-spin" aria-hidden="true" />
            Uploading
          </span>
        )}
      </TableCell>
    </TableRow>
  ))
}
