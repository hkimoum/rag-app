import {
  InputGroup,
  InputGroupAddon,
  InputGroupTextarea,
} from '@/components/ui/input-group'
import { cn } from '@/lib/utils'
import { useRef } from 'react'
import ConversationFormSubmit from '#/features/conversation/components/form/conversation-form-submit'
import ConversationFormAttachment from '#/features/conversation/components/form/conversation-form-attachment'

interface ConversationFormProps {
  value: string
  canSend: boolean
  busy: boolean
  onStop: () => void
  onChange: (value: string) => void
  onSubmit: () => void
}
export default function ConversationForm({
  value,
  canSend,
  busy,
  onStop,
  onChange,
  onSubmit,
}: ConversationFormProps) {
  const formRef = useRef<HTMLFormElement>(null)
  const hasLineBreak = value.includes('\n')

  return (
    <form
      ref={formRef}
      onSubmit={(event) => {
        event.preventDefault()
        onSubmit()
      }}
      className="w-full"
    >
      <InputGroup className={cn(!hasLineBreak && 'items-end')}>
        {!hasLineBreak && (
          <InputGroupAddon align="inline-start" className="pb-1.5">
            <ConversationFormAttachment />
          </InputGroupAddon>
        )}
        <InputGroupTextarea
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder="Ask the agent..."
          aria-label="Message"
          className={cn(
            'bg-transparent! text-foreground dark:bg-transparent!',
            hasLineBreak ? 'min-h-14' : 'min-h-11 py-3',
          )}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey) {
              event.preventDefault()
              formRef.current?.requestSubmit()
            }
          }}
        />
        {hasLineBreak ? (
          <InputGroupAddon align="block-end" className="pt-1">
            <ConversationFormAttachment />
            <ConversationFormSubmit
              busy={busy}
              canSend={canSend}
              onStop={() => onStop()}
            />
          </InputGroupAddon>
        ) : (
          <InputGroupAddon align="inline-end" className="pb-1.5">
            <ConversationFormSubmit
              busy={busy}
              canSend={canSend}
              onStop={() => onStop()}
            />
          </InputGroupAddon>
        )}
      </InputGroup>
    </form>
  )
}
