import {
  InputGroup,
  InputGroupAddon,
  InputGroupButton,
  InputGroupTextarea,
} from '@/components/ui/input-group'
import { ArrowUpIcon } from 'lucide-react'
import { useRef } from 'react'

interface NewConversationFormProps {
  value: string
  canSend: boolean
  onChange: (value: string) => void
  onSubmit: () => void
}

export default function NewConversationForm({
  value,
  canSend,
  onChange,
  onSubmit,
}: NewConversationFormProps) {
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
      <InputGroup>
        <InputGroupTextarea
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder="Ask the agent..."
          aria-label="Message"
          className="bg-transparent! text-foreground dark:bg-transparent! min-h-11 py-3"
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey) {
              event.preventDefault()
              formRef.current?.requestSubmit()
            }
          }}
        />
        <InputGroupAddon align="inline-end" className="pb-1.5">
          <InputGroupButton
            type="submit"
            variant="default"
            size="icon-sm"
            disabled={!canSend}
            className="ml-auto"
          >
            <ArrowUpIcon />
            <span className="sr-only">Send</span>
          </InputGroupButton>
        </InputGroupAddon>
      </InputGroup>
    </form>
  )
}
