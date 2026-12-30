import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
} from '#/components/ui/sidebar'
import Conversations from '#/features/conversation/components/conversations'

export default function NavConversations() {
  return (
    <SidebarGroup className="group-data-[collapsible=icon]:hidden">
      <SidebarGroupLabel>Conversations</SidebarGroupLabel>
      <SidebarMenu className="gap-0.5">
        <Conversations />
      </SidebarMenu>
    </SidebarGroup>
  )
}
