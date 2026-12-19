import { SidebarTrigger } from '@/components/ui/sidebar'

interface ConversationHeaderProps {
  title?: string
  description?: string
}
export default function ConversationHeader({
  title = 'New Thread',
  description = 'Ask the agent to change your code.',
}: ConversationHeaderProps) {
  return (
    <div className="flex items-start gap-3 px-4 lg:px-[20%] pt-8 pb-4">
      <SidebarTrigger className="md:hidden" />
      <div className="flex flex-col gap-1">
        <div className="font-medium">{title}</div>
        <div className="text-sm text-muted-foreground">{description}</div>
      </div>
    </div>
  )
}
