import type { ChangeEvent } from 'react'
import { useRef } from 'react'
import { UploadIcon } from 'lucide-react'
import { Button } from '#/components/ui/button'

interface ImportFileButtonProps {
  onFilesSelected: (files: FileList) => void
}

export default function ImportFileButton({
  onFilesSelected,
}: ImportFileButtonProps) {
  const inputRef = useRef<HTMLInputElement>(null)

  function onChange(event: ChangeEvent<HTMLInputElement>) {
    if (event.target.files) onFilesSelected(event.target.files)
    // Without a reset, picking the same file again fires no change event.
    event.target.value = ''
  }

  return (
    <>
      <Button onClick={() => inputRef.current?.click()}>
        <UploadIcon data-icon="inline-start" aria-hidden="true" />
        Import file
      </Button>
      <input ref={inputRef} type="file" multiple hidden onChange={onChange} />
    </>
  )
}
