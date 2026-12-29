import { useEffect, useEffectEvent, useState } from 'react'

/** Accepts files dropped anywhere in the window and reports whether some are being dragged over it. */
export function useWindowFileDrop(onFilesDropped: (files: FileList) => void) {
  const [isDraggingFiles, setIsDraggingFiles] = useState(false)
  const handleFilesDropped = useEffectEvent(onFilesDropped)

  useEffect(() => {
    function onDragOver(event: DragEvent) {
      if (!event.dataTransfer?.types.includes('Files')) return
      // Without this the browser opens the dropped file instead of firing `drop`.
      event.preventDefault()
      setIsDraggingFiles(true)
    }

    function onDragLeave(event: DragEvent) {
      // A null related target means the pointer left the window, not just an element.
      if (event.relatedTarget === null) setIsDraggingFiles(false)
    }

    function onDrop(event: DragEvent) {
      if (!event.dataTransfer?.types.includes('Files')) return
      event.preventDefault()
      setIsDraggingFiles(false)
      handleFilesDropped(event.dataTransfer.files)
    }

    window.addEventListener('dragover', onDragOver)
    window.addEventListener('dragleave', onDragLeave)
    window.addEventListener('drop', onDrop)
    return () => {
      window.removeEventListener('dragover', onDragOver)
      window.removeEventListener('dragleave', onDragLeave)
      window.removeEventListener('drop', onDrop)
    }
  }, [])

  return isDraggingFiles
}
