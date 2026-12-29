import { FileIcon } from 'lucide-react'
import { TableCell } from '#/components/ui/table'

export default function FileNameCell({ fileName }: { fileName: string }) {
  return (
    // `w-full max-w-0` lets the column fill the table while long names truncate.
    <TableCell className="w-full max-w-0">
      <span className="flex items-center gap-2">
        <FileIcon
          className="size-4 shrink-0 text-muted-foreground"
          aria-hidden="true"
        />
        <span className="truncate" title={fileName}>
          {fileName}
        </span>
      </span>
    </TableCell>
  )
}
