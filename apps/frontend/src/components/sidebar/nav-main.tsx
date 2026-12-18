import { SquarePenIcon } from 'lucide-react'
import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '#/components/ui/sidebar'
import Conversations from '#/features/conversation/components/conversations'

export default function NavMain() {
  return (
    <SidebarGroup>
      <SidebarGroupLabel>Conversation</SidebarGroupLabel>
      <SidebarMenu>
        <SidebarMenuItem>
          <SidebarMenuButton tooltip="New Conversation">
            <SquarePenIcon />
            <span>New Conversation</span>
          </SidebarMenuButton>
        </SidebarMenuItem>
        <Conversations />
      </SidebarMenu>
    </SidebarGroup>
  )
}
