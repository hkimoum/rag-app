import { FileTextIcon } from 'lucide-react'
import { getAttachmentDownloadUrl } from '#/features/attachment/api/api'

interface DocumentSourceProps {
  attachmentId: string
  fileName: string
}

/** An uploaded document the agent searched; unlike `Source`, it loads no outside favicon. */
export default function DocumentSource({
  attachmentId,
  fileName,
}: DocumentSourceProps) {
  return (
    <a
      href={getAttachmentDownloadUrl(attachmentId)}
      title={fileName}
      aria-label={`Download ${fileName}`}
      className="inline-flex h-6 max-w-64 items-center gap-1.5 rounded-lg border px-2 text-xs no-underline transition-colors hover:border-ring hover:text-primary"
    >
      <FileTextIcon className="size-3.5 shrink-0" aria-hidden="true" />
      <span className="truncate">{fileName}</span>
    </a>
  )
}
