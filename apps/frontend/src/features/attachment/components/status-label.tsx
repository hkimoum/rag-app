import { Loader2Icon, OctagonXIcon } from 'lucide-react'

export function ProgressLabel({ text }: { text: string }) {
  return (
    <span role="status" className="flex items-center gap-1.5">
      <Loader2Icon
        className="size-3.5 shrink-0 animate-spin motion-reduce:animate-none"
        aria-hidden="true"
      />
      {text}
    </span>
  )
}

export function FailureLabel({ text }: { text: string }) {
  return (
    <span role="alert" className="flex items-center gap-1.5 text-destructive">
      <OctagonXIcon className="size-3.5 shrink-0" aria-hidden="true" />
      {text}
    </span>
  )
}
