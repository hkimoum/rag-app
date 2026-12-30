import { FileUpIcon } from 'lucide-react'
import {
  Empty,
  EmptyContent,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from '#/components/ui/empty'
import ImportFileButton from '#/features/attachment/components/import-file-button'

interface EmptyAttachmentsProps {
  onFilesSelected: (files: FileList) => void
}

export default function EmptyAttachments({
  onFilesSelected,
}: EmptyAttachmentsProps) {
  return (
    <Empty className="border">
      <EmptyHeader>
        <EmptyMedia variant="icon">
          <FileUpIcon />
        </EmptyMedia>
        <EmptyTitle>No documents yet</EmptyTitle>
        <EmptyDescription>
          Import a file or drop it anywhere on this page. The agent can then
          search it to answer your questions.
        </EmptyDescription>
      </EmptyHeader>
      <EmptyContent>
        <ImportFileButton onFilesSelected={onFilesSelected} />
      </EmptyContent>
    </Empty>
  )
}
