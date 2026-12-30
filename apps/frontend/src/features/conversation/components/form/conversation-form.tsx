import {
  InputGroup,
  InputGroupAddon,
  InputGroupTextarea,
} from '@/components/ui/input-group'
import { useRef } from 'react'
import ConversationFormSubmit from '#/features/conversation/components/form/conversation-form-submit'
import ConversationFormAttachment from '#/features/conversation/components/form/conversation-form-attachment'

interface ConversationFormProps {
  value: string
  canSend: boolean
  busy?: boolean
  autoFocus?: boolean
  onStop?: () => void
  onChange: (value: string) => void
  onSubmit: () => void
}
export default function ConversationForm({
  value,
  canSend,
  busy = false,
  autoFocus = false,
  onStop,
  onChange,
  onSubmit,
}: ConversationFormProps) {
  const formRef = useRef<HTMLFormElement>(null)

  return (
    <form
      ref={formRef}
      onSubmit={(event) => {
        event.preventDefault()
        onSubmit()
      }}
      className="w-full"
    >
      <InputGroup className="rounded-2xl bg-background shadow-sm">
        <InputGroupTextarea
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder="Ask about your documents…"
          aria-label="Message"
          autoFocus={autoFocus}
          className="max-h-60 min-h-12 bg-transparent! px-4 pt-3 text-foreground md:text-[15px]"
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey) {
              event.preventDefault()
              formRef.current?.requestSubmit()
            }
          }}
        />
        <InputGroupAddon align="block-end">
          <ConversationFormAttachment />
          <ConversationFormSubmit
            busy={busy}
            canSend={canSend}
            onStop={onStop}
          />
        </InputGroupAddon>
      </InputGroup>
    </form>
  )
}
