import { useMutation, useQueryClient } from '@tanstack/react-query'
import { UploadIcon } from 'lucide-react'
import { uploadAttachmentMutationOptions } from '#/features/attachment/api/mutations'
import { attachmentsQueryOptions } from '#/features/attachment/api/queries'
import AttachmentsGrid from '#/features/attachment/components/attachments-grid'
import ImportFileButton from '#/features/attachment/components/import-file-button'
import ConversationHeader from '#/features/conversation/components/conversation-header'
import { useWindowFileDrop } from '#/hooks/use-window-file-drop'

export default function Documents() {
  const queryClient = useQueryClient()
  const { mutate } = useMutation({
    ...uploadAttachmentMutationOptions,
    // Returning the promise keeps the upload pending until the refreshed list shows it.
    onSuccess: () =>
      queryClient.invalidateQueries({
        queryKey: attachmentsQueryOptions.queryKey,
      }),
  })
  const isDraggingFiles = useWindowFileDrop(uploadFiles)

  function uploadFiles(files: FileList) {
    for (const file of Array.from(files)) {
      mutate(file)
    }
  }

  return (
    <div className="flex h-full w-full flex-col overflow-y-auto">
      <ConversationHeader title="Documents" className="md:hidden" />
      <div className="page-column flex flex-1 flex-col gap-6 pb-8 md:pt-8">
        <div className="flex items-center justify-between gap-4 md:items-start">
          <div>
            <h1 className="hidden text-2xl font-semibold tracking-tight md:block">
              Documents
            </h1>
            <p className="text-sm text-muted-foreground">
              The agent searches these to answer you.
            </p>
          </div>
          <ImportFileButton onFilesSelected={uploadFiles} />
        </div>
        <AttachmentsGrid onFilesSelected={uploadFiles} />
      </div>
      {isDraggingFiles && (
        <div className="pointer-events-none fixed inset-2 z-50 flex flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed border-ring bg-background/80 text-sm font-medium backdrop-blur-xs">
          <UploadIcon className="size-5" aria-hidden="true" />
          Drop files to import
        </div>
      )}
    </div>
  )
}
