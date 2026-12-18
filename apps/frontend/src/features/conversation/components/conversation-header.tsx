import { SidebarTrigger } from '@/components/ui/sidebar'

export default function ConversationHeader() {
  return (
    <div className="flex items-start gap-3 px-4 lg:px-[20%] pt-8 pb-4">
      <SidebarTrigger className="md:hidden" />
      <div className="flex flex-col gap-1">
        <div className="font-medium">New Thread</div>
        <div className="text-sm text-muted-foreground">
          Ask the agent to change your code.
        </div>
      </div>
    </div>
  )
}
