import type { ReactNode } from 'react'
import { FileTextIcon } from 'lucide-react'
import { cn } from 'cn'

interface AttachmentCardProps {
  fileName: string
  /** Stored documents have one; uploads that did not finish do not. */
  downloadUrl?: string
  actions?: ReactNode
  /** The line under the file name, such as a date or an upload status. */
  children: ReactNode
}

export default function AttachmentCard({
  fileName,
  downloadUrl,
  actions,
  children,
}: AttachmentCardProps) {
  return (
    <li
      className={cn(
        'relative flex min-w-0 flex-col rounded-xl border bg-card p-3 transition-colors',
        downloadUrl &&
          'hover:border-ring has-[[data-slot=file-name]:focus-visible]:ring-3 has-[[data-slot=file-name]:focus-visible]:ring-ring/50',
      )}
    >
      <div className="flex h-31 items-center justify-center pt-5">
        <FileTypeIcon fileName={fileName} isDimmed={!downloadUrl} />
      </div>
      {downloadUrl ? (
        // The `after` layer makes the whole card clickable.
        <a
          href={downloadUrl}
          data-slot="file-name"
          title={fileName}
          className="line-clamp-2 text-sm font-medium wrap-anywhere outline-none after:absolute after:inset-0 after:rounded-xl"
        >
          <bdi>{fileName}</bdi>
        </a>
      ) : (
        <span
          title={fileName}
          className="line-clamp-2 text-sm font-medium wrap-anywhere"
        >
          <bdi>{fileName}</bdi>
        </span>
      )}
      <div className="mt-1 text-xs text-muted-foreground">{children}</div>
      {/* Last in the DOM, so the actions stay above the clickable layer. */}
      {actions && (
        <div className="absolute top-1.5 right-1.5 flex">{actions}</div>
      )}
    </li>
  )
}

interface FileTypeIconProps {
  fileName: string
  isDimmed: boolean
}

function FileTypeIcon({ fileName, isDimmed }: FileTypeIconProps) {
  const extension = getFileExtension(fileName)
  const isPdf = extension === 'pdf'

  return (
    <span
      aria-hidden="true"
      className={cn(
        'flex max-w-full flex-col items-center gap-1 text-muted-foreground',
        isPdf && !isDimmed && 'text-red-600 dark:text-red-500',
        isDimmed && 'opacity-40',
      )}
    >
      <FileTextIcon className="size-11" strokeWidth={1.25} />
      <span className="max-w-full truncate text-[11px] font-semibold tracking-wide uppercase">
        {extension || 'file'}
      </span>
    </span>
  )
}

function getFileExtension(fileName: string): string {
  const dotIndex = fileName.lastIndexOf('.')
  // A leading dot, as in `.env`, starts a name and not an extension.
  return dotIndex > 0 ? fileName.slice(dotIndex + 1).toLowerCase() : ''
}
