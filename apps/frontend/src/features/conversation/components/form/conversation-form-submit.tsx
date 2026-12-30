import { InputGroupButton } from '#/components/ui/input-group'
import { ArrowUpIcon, SquareIcon } from 'lucide-react'

interface ConversationFormSubmitProps {
  canSend: boolean
  busy: boolean
  onStop?: () => void
}

export default function ConversationFormSubmit({
  busy,
  onStop,
  canSend,
}: ConversationFormSubmitProps) {
  if (busy) {
    return (
      <InputGroupButton
        type="button"
        variant="default"
        size="icon-sm"
        onClick={onStop}
        className="ml-auto"
      >
        <SquareIcon />
        <span className="sr-only">Stop generating</span>
      </InputGroupButton>
    )
  } else {
    return (
      <InputGroupButton
        type="submit"
        variant="default"
        size="icon-sm"
        // Not `disabled`: that would fade the whole message box.
        aria-disabled={!canSend}
        className="ml-auto aria-disabled:bg-muted aria-disabled:text-muted-foreground"
      >
        <ArrowUpIcon />
        <span className="sr-only">Send</span>
      </InputGroupButton>
    )
  }
}
