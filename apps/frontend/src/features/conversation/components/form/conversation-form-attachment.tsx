import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { InputGroupButton } from '@/components/ui/input-group'
import { GlobeIcon, PaperclipIcon, PlusIcon, TelescopeIcon } from 'lucide-react'

export default function ConversationFormAttachment() {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger
        render={
          <InputGroupButton
            aria-label="Add context"
            type="button"
            size="icon-sm"
            variant="outline"
          >
            <PlusIcon />
          </InputGroupButton>
        }
      />
      <DropdownMenuContent align="start" side="top" className="w-44">
        <DropdownMenuItem>
          <PaperclipIcon />
          Add Photos & Files
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem>
          <TelescopeIcon />
          Deep Research
        </DropdownMenuItem>
        <DropdownMenuItem>
          <GlobeIcon />
          Web Search
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
