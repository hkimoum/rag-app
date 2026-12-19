import {
  Empty,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from '@/components/ui/empty'
import { MessageCircleDashedIcon } from 'lucide-react'

export default function MessagesEmpty() {
  return (
    <Empty className="h-full">
      <EmptyHeader>
        <EmptyMedia variant="icon">
          <MessageCircleDashedIcon />
        </EmptyMedia>
        <EmptyTitle>What should we build?</EmptyTitle>
        <EmptyDescription>
          The agent can read your code, run commands and make changes. Press
          send to start.
        </EmptyDescription>
      </EmptyHeader>
    </Empty>
  )
}
