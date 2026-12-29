import type { ReactNode } from 'react'
import { SidebarTrigger } from '@/components/ui/sidebar'

interface ConversationHeaderProps {
  title?: string
  description?: string
  action?: ReactNode
}
export default function ConversationHeader({
  title = 'New Thread',
  description = 'Ask the agent to change your code.',
  action,
}: ConversationHeaderProps) {
  return (
    <div className="flex items-start gap-3 px-4 lg:px-[20%] pt-8 pb-4">
      <SidebarTrigger className="md:hidden" />
      <div className="flex flex-col gap-1">
        <div className="font-medium">{title}</div>
        <div className="text-sm text-muted-foreground">{description}</div>
      </div>
      {action && <div className="ml-auto shrink-0">{action}</div>}
    </div>
  )
}
