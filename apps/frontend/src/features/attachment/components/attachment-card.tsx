import type { ReactNode } from 'react'
import DocumentSheet from '#/features/attachment/components/document-sheet'

interface AttachmentCardProps {
  fileName: string
  downloadUrl?: string
  isSearchable?: boolean
  actions?: ReactNode
  children: ReactNode
}

export default function AttachmentCard({
  fileName,
  downloadUrl,
  isSearchable = false,
  actions,
  children,
}: AttachmentCardProps) {
  return (
    <li className="relative isolate flex min-w-0 flex-col">
      <DocumentSheet isSearchable={isSearchable} />
      {downloadUrl ? (
        <a
          href={downloadUrl}
          data-slot="file-name"
          title={fileName}
          className="mt-2.5 line-clamp-2 text-sm font-medium wrap-anywhere outline-none after:absolute after:inset-0 after:rounded-xl hover:text-primary focus-visible:after:ring-3 focus-visible:after:ring-ring/50"
        >
          <bdi>{fileName}</bdi>
        </a>
      ) : (
        <span
          title={fileName}
          className="mt-2.5 line-clamp-2 text-sm font-medium wrap-anywhere"
        >
          <bdi>{fileName}</bdi>
        </span>
      )}
      <div className="pointer-events-none z-10 mt-1 text-xs text-muted-foreground [&_button]:pointer-events-auto">
        {children}
      </div>
      {actions && (
        <div className="absolute top-1 right-1 z-10 flex flex-col text-muted-foreground">
          {actions}
        </div>
      )}
    </li>
  )
}
