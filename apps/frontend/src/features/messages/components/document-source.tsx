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
      className="inline-flex h-5 max-w-48 items-center gap-1 rounded-full bg-muted pr-2 pl-1 text-xs text-muted-foreground no-underline transition-colors duration-150 hover:bg-muted-foreground/30 hover:text-primary"
    >
      <FileTextIcon className="size-3.5 shrink-0" aria-hidden="true" />
      <span className="truncate">{fileName}</span>
    </a>
  )
}
